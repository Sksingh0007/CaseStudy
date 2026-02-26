"""
Service layer for tenant (brand) management operations.
"""
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status
from app.models import Tenant
from app.schemas import TenantCreate, TenantUpdate
from typing import Optional


def get_tenant_by_name(db: Session, name: str) -> Optional[Tenant]:
    return db.query(Tenant).filter(Tenant.name == name).first()


def get_tenant_by_id(db: Session, tenant_id: str) -> Optional[Tenant]:
    return db.query(Tenant).filter(Tenant.id == tenant_id).first()


def get_tenant_or_404(db: Session, tenant_name: str) -> Tenant:
    tenant = get_tenant_by_name(db, tenant_name)
    if not tenant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Tenant '{tenant_name}' not found")
    if not tenant.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f"Tenant '{tenant_name}' is inactive")
    return tenant


def list_tenants(db: Session, page: int = 1, page_size: int = 20) -> dict:
    query = db.query(Tenant)
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return {"total": total, "page": page, "page_size": page_size, "items": items}


def create_tenant(db: Session, data: TenantCreate) -> Tenant:
    existing = get_tenant_by_name(db, data.name)
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"Tenant '{data.name}' already exists")
    tenant = Tenant(**data.model_dump())
    db.add(tenant)
    try:
        db.commit()
        db.refresh(tenant)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Tenant creation failed due to conflict")
    return tenant


def update_tenant(db: Session, tenant_name: str, data: TenantUpdate) -> Tenant:
    tenant = get_tenant_or_404(db, tenant_name)
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(tenant, key, value)
    db.commit()
    db.refresh(tenant)
    return tenant


def delete_tenant(db: Session, tenant_name: str) -> None:
    tenant = get_tenant_by_name(db, tenant_name)
    if not tenant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Tenant '{tenant_name}' not found")
    db.delete(tenant)
    db.commit()