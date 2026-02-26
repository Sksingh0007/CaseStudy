"""
Service layer for user management operations.
"""
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status
from app.models import User, RoleEnum
from app.schemas import UserCreate, UserUpdate
from typing import Optional


def get_user_by_keycloak_id(db: Session, keycloak_id: str) -> Optional[User]:
    return db.query(User).filter(User.keycloak_id == keycloak_id).first()


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    return db.query(User).filter(User.username == username).first()


def get_user_by_id(db: Session, user_id: str) -> Optional[User]:
    return db.query(User).filter(User.id == user_id).first()


def get_user_or_404(db: Session, user_id: str) -> User:
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


def get_or_create_user(db: Session, keycloak_id: str, username: str, email: str) -> User:
    """
    Get existing user or auto-create from Keycloak token data.
    This handles first-time login automatically.
    """
    user = get_user_by_keycloak_id(db, keycloak_id)
    if not user:
        user = User(keycloak_id=keycloak_id, username=username, email=email, role=RoleEnum.USER)
        db.add(user)
        try:
            db.commit()
            db.refresh(user)
        except IntegrityError:
            db.rollback()
            # Might happen if username conflict - fetch existing
            user = get_user_by_keycloak_id(db, keycloak_id)
    return user


def list_users(db: Session, tenant_id: Optional[str] = None, page: int = 1, page_size: int = 20) -> dict:
    query = db.query(User)
    if tenant_id:
        query = query.filter(User.tenant_id == tenant_id)
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return {"total": total, "page": page, "page_size": page_size, "items": items}


def create_user(db: Session, data: UserCreate) -> User:
    if get_user_by_username(db, data.username):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"Username '{data.username}' already exists")
    if get_user_by_keycloak_id(db, data.keycloak_id):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User with this Keycloak ID already exists")
    user = User(**data.model_dump())
    db.add(user)
    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User creation failed due to conflict")
    return user


def update_user(db: Session, user_id: str, data: UserUpdate) -> User:
    user = get_user_or_404(db, user_id)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(user, key, value)
    db.commit()
    db.refresh(user)
    return user


def delete_user(db: Session, user_id: str) -> None:
    user = get_user_or_404(db, user_id)
    db.delete(user)
    db.commit()