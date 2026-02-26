"""
Service layer for product and category management.
"""
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import or_
from fastapi import HTTPException, status
from app.models import Product, Category
from app.schemas import ProductCreate, ProductUpdate, CategoryCreate
from typing import Optional


# ─── Category Services ────────────────────────────────────────────────────────

def list_categories(db: Session, tenant_id: str) -> list:
    return db.query(Category).filter(Category.tenant_id == tenant_id).all()


def create_category(db: Session, tenant_id: str, data: CategoryCreate) -> Category:
    existing = db.query(Category).filter(
        Category.slug == data.slug, Category.tenant_id == tenant_id
    ).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"Category slug '{data.slug}' already exists")
    category = Category(**data.model_dump(), tenant_id=tenant_id)
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


def delete_category(db: Session, tenant_id: str, category_id: str) -> None:
    category = db.query(Category).filter(
        Category.id == category_id, Category.tenant_id == tenant_id
    ).first()
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    db.delete(category)
    db.commit()


# ─── Product Services ─────────────────────────────────────────────────────────

def get_product_or_404(db: Session, product_id: str, tenant_id: Optional[str] = None) -> Product:
    query = db.query(Product).filter(Product.id == product_id)
    if tenant_id:
        query = query.filter(Product.tenant_id == tenant_id)
    product = query.first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return product


def list_products(
    db: Session,
    tenant_id: str,
    page: int = 1,
    page_size: int = 20,
    category_id: Optional[str] = None,
    search: Optional[str] = None,
    active_only: bool = True,
) -> dict:
    query = db.query(Product).filter(Product.tenant_id == tenant_id)

    if active_only:
        query = query.filter(Product.is_active == True)

    # Filter by category
    if category_id:
        query = query.filter(Product.category_id == category_id)

    # Search by name (contains search term)
    if search:
        query = query.filter(Product.name.ilike(f"%{search}%"))

    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return {"total": total, "page": page, "page_size": page_size, "items": items}


def create_product(db: Session, tenant_id: str, data: ProductCreate) -> Product:
    # Validate category belongs to this tenant if provided
    if data.category_id:
        category = db.query(Category).filter(
            Category.id == data.category_id, Category.tenant_id == tenant_id
        ).first()
        if not category:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Category not found for this tenant")

    product = Product(**data.model_dump(), tenant_id=tenant_id)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def update_product(db: Session, tenant_id: str, product_id: str, data: ProductUpdate) -> Product:
    product = get_product_or_404(db, product_id, tenant_id)

    if data.category_id is not None:
        category = db.query(Category).filter(
            Category.id == data.category_id, Category.tenant_id == tenant_id
        ).first()
        if not category:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Category not found for this tenant")

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(product, key, value)
    db.commit()
    db.refresh(product)
    return product


def update_product_quantity(db: Session, tenant_id: str, product_id: str, quantity: int) -> Product:
    product = get_product_or_404(db, product_id, tenant_id)
    product.available_quantity = quantity
    db.commit()
    db.refresh(product)
    return product


def delete_product(db: Session, tenant_id: str, product_id: str) -> None:
    product = get_product_or_404(db, product_id, tenant_id)
    db.delete(product)
    db.commit()