"""
Service layer for favourite product management (bonus feature).
"""
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status
from app.models import FavouriteProduct, Product


def toggle_favourite(db: Session, user_id: str, product_id: str) -> dict:
    """Mark or unmark a product as favourite. Returns action taken."""
    # Verify product exists
    product = db.query(Product).filter(Product.id == product_id, Product.is_active == True).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    existing = db.query(FavouriteProduct).filter(
        FavouriteProduct.user_id == user_id,
        FavouriteProduct.product_id == product_id
    ).first()

    if existing:
        db.delete(existing)
        db.commit()
        return {"action": "unmarked", "product_id": product_id}
    else:
        fav = FavouriteProduct(user_id=user_id, product_id=product_id)
        db.add(fav)
        try:
            db.commit()
            db.refresh(fav)
        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Already marked as favourite")
        return {"action": "marked", "product_id": product_id, "id": fav.id}


def get_favourites(db: Session, user_id: str, page: int = 1, page_size: int = 20) -> dict:
    query = (
        db.query(FavouriteProduct)
        .filter(FavouriteProduct.user_id == user_id)
        .options(joinedload(FavouriteProduct.product))
        .order_by(FavouriteProduct.created_at.desc())
    )
    total = db.query(FavouriteProduct).filter(FavouriteProduct.user_id == user_id).count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return {"total": total, "page": page, "page_size": page_size, "items": items}