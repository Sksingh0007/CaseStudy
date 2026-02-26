"""
Service layer for order management.
Handles order creation with stock validation and history retrieval.
"""
from sqlalchemy.orm import Session, joinedload
from fastapi import HTTPException, status
from app.models import Order, OrderItem, Product
from app.schemas import OrderCreate
from typing import Optional


def create_order(db: Session, user_id: str, data: OrderCreate) -> Order:
    """
    Create an order with multiple items.
    Validates that each item's requested quantity <= product's available quantity.
    Reduces available stock after successful order creation.
    """
    # Validate all items first before making any changes (atomic-style)
    validated_items = []
    for item_data in data.items:
        product = db.query(Product).filter(
            Product.id == item_data.product_id,
            Product.is_active == True
        ).first()
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Product '{item_data.product_id}' not found or inactive"
            )
        if item_data.quantity > product.available_quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"Insufficient stock for '{product.name}'. "
                    f"Requested: {item_data.quantity}, Available: {product.available_quantity}"
                )
            )
        if item_data.quantity < 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Quantity must be at least 1 for product '{product.name}'"
            )
        validated_items.append((item_data, product))

    # All validations passed — create order
    total_quantity = sum(item.quantity for item, _ in validated_items)
    total_amount = sum(item.quantity * product.price for item, product in validated_items)

    order = Order(
        user_id=user_id,
        total_quantity=total_quantity,
        total_amount=round(total_amount, 2),
        status="confirmed",
    )
    db.add(order)
    db.flush()  # Get order.id without committing

    # Create order items and deduct stock
    for item_data, product in validated_items:
        order_item = OrderItem(
            order_id=order.id,
            product_id=product.id,
            quantity=item_data.quantity,
            unit_price=product.price,
            subtotal=round(item_data.quantity * product.price, 2),
        )
        db.add(order_item)
        product.available_quantity -= item_data.quantity  # Deduct stock

    db.commit()
    db.refresh(order)
    return order


def get_order_history(
    db: Session,
    user_id: str,
    page: int = 1,
    page_size: int = 20,
) -> dict:
    """Get paginated order history for a user with items eagerly loaded."""
    query = (
        db.query(Order)
        .filter(Order.user_id == user_id)
        .options(joinedload(Order.items).joinedload(OrderItem.product))
        .order_by(Order.created_at.desc())
    )
    total = db.query(Order).filter(Order.user_id == user_id).count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return {"total": total, "page": page, "page_size": page_size, "items": items}


def get_order_by_id(db: Session, order_id: str, user_id: str) -> Optional[Order]:
    return (
        db.query(Order)
        .filter(Order.id == order_id, Order.user_id == user_id)
        .options(joinedload(Order.items).joinedload(OrderItem.product))
        .first()
    )