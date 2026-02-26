"""
User-facing router for orders and favourite products.
All authenticated users can access these endpoints.
"""
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user, CurrentUser
from app.schemas import OrderCreate, OrderResponse, FavouriteResponse
from app.services import order_service, favourite_service, user_service

router = APIRouter(tags=["User - Orders & Favourites"])


def get_current_db_user(
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get or create the local DB user record from the Keycloak token."""
    return user_service.get_or_create_user(db, current_user.keycloak_id, current_user.username, current_user.email)


# ─── Order Endpoints ──────────────────────────────────────────────────────────

@router.post("/orders", response_model=OrderResponse, status_code=201, summary="Create a new order")
def create_order(
    data: OrderCreate,
    db: Session = Depends(get_db),
    db_user=Depends(get_current_db_user),
):
    """
    Create an order with one or more items.
    Stock is validated and reduced upon successful order creation.
    """
    return order_service.create_order(db, db_user.id, data)


@router.get("/orders", summary="Get order history (paginated)")
def get_order_history(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    db_user=Depends(get_current_db_user),
):
    result = order_service.get_order_history(db, db_user.id, page, page_size)
    result["items"] = [OrderResponse.model_validate(o) for o in result["items"]]
    return result


@router.get("/orders/{order_id}", response_model=OrderResponse, summary="Get single order")
def get_order(
    order_id: str,
    db: Session = Depends(get_db),
    db_user=Depends(get_current_db_user),
):
    order = order_service.get_order_by_id(db, order_id, db_user.id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return order


# ─── Favourite Endpoints ──────────────────────────────────────────────────────

@router.post("/favourites/{product_id}", summary="Toggle favourite product (mark/unmark)")
def toggle_favourite(
    product_id: str,
    db: Session = Depends(get_db),
    db_user=Depends(get_current_db_user),
):
    """Mark or unmark a product as favourite. Calling again will toggle."""
    return favourite_service.toggle_favourite(db, db_user.id, product_id)


@router.get("/favourites", summary="List favourite products (paginated)")
def list_favourites(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    db_user=Depends(get_current_db_user),
):
    result = favourite_service.get_favourites(db, db_user.id, page, page_size)
    result["items"] = [FavouriteResponse.model_validate(f) for f in result["items"]]
    return result