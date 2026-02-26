"""
Admin router for platform-level management.
Only accessible by users with the 'admin' role.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import require_admin, CurrentUser
from app.schemas import (
    TenantCreate, TenantUpdate, TenantResponse,
    UserCreate, UserUpdate, UserResponse, PaginatedResponse
)
from app.services import tenant_service, user_service

router = APIRouter(prefix="/admin", tags=["Admin"], dependencies=[Depends(require_admin)])


# ─── Tenant Management ────────────────────────────────────────────────────────

@router.get("/tenants", summary="List all tenants")
def list_tenants(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    result = tenant_service.list_tenants(db, page, page_size)
    result["items"] = [TenantResponse.model_validate(t) for t in result["items"]]
    return result


@router.post("/tenants", response_model=TenantResponse, status_code=201, summary="Create new tenant")
def create_tenant(data: TenantCreate, db: Session = Depends(get_db)):
    return tenant_service.create_tenant(db, data)


@router.get("/tenants/{tenant_name}", response_model=TenantResponse, summary="Get tenant details")
def get_tenant(tenant_name: str, db: Session = Depends(get_db)):
    return tenant_service.get_tenant_or_404(db, tenant_name)


@router.patch("/tenants/{tenant_name}", response_model=TenantResponse, summary="Update tenant")
def update_tenant(tenant_name: str, data: TenantUpdate, db: Session = Depends(get_db)):
    return tenant_service.update_tenant(db, tenant_name, data)


@router.delete("/tenants/{tenant_name}", status_code=204, summary="Delete tenant")
def delete_tenant(tenant_name: str, db: Session = Depends(get_db)):
    tenant_service.delete_tenant(db, tenant_name)


# ─── User Management ──────────────────────────────────────────────────────────

@router.get("/users", summary="List all users")
def list_users(
    tenant_id: str = Query(None, description="Filter by tenant ID"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    result = user_service.list_users(db, tenant_id, page, page_size)
    result["items"] = [UserResponse.model_validate(u) for u in result["items"]]
    return result


@router.post("/users", response_model=UserResponse, status_code=201, summary="Create user (admin)")
def create_user(data: UserCreate, db: Session = Depends(get_db)):
    return user_service.create_user(db, data)


@router.get("/users/{user_id}", response_model=UserResponse, summary="Get user by ID")
def get_user(user_id: str, db: Session = Depends(get_db)):
    return user_service.get_user_or_404(db, user_id)


@router.patch("/users/{user_id}", response_model=UserResponse, summary="Update user (role, tenant, active)")
def update_user(user_id: str, data: UserUpdate, db: Session = Depends(get_db)):
    return user_service.update_user(db, user_id, data)


@router.delete("/users/{user_id}", status_code=204, summary="Delete user")
def delete_user(user_id: str, db: Session = Depends(get_db)):
    user_service.delete_user(db, user_id)