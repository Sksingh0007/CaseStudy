"""
Tenant-scoped router for product and category management.
Endpoints are at /{tenant_name}/... level.
Tenant users can only manage their own tenant's products.
Admins can manage any tenant.
"""
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user, CurrentUser, require_tenant_access
from app.schemas import (
    ProductCreate, ProductUpdate, ProductQuantityUpdate, ProductResponse,
    CategoryCreate, CategoryResponse,
)
from app.services import product_service, tenant_service

router = APIRouter(tags=["Tenant - Products"])


def get_tenant_and_check_access(
    tenant_name: str,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    """
    Shared dependency:
    - Validates that the tenant exists and is active.
    - For write operations: verifies the caller has access to this tenant.
    """
    tenant = tenant_service.get_tenant_or_404(db, tenant_name)
    return tenant


def require_tenant_write_access(
    tenant_name: str,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    """
    Requires the user to be a tenant user for this specific tenant, or an admin.
    Enforces the rule: tenant user cannot access another tenant's domain.
    """
    tenant = tenant_service.get_tenant_or_404(db, tenant_name)
    require_tenant_access(tenant_name, current_user)
    return tenant


# ─── Category Endpoints ───────────────────────────────────────────────────────

@router.get("/{tenant_name}/categories", response_model=list[CategoryResponse], summary="List categories for tenant")
def list_categories(
    tenant_name: str,
    tenant=Depends(get_tenant_and_check_access),
    db: Session = Depends(get_db),
):
    return product_service.list_categories(db, tenant.id)


@router.post("/{tenant_name}/categories", response_model=CategoryResponse, status_code=201, summary="Create category")
def create_category(
    tenant_name: str,
    data: CategoryCreate,
    tenant=Depends(require_tenant_write_access),
    db: Session = Depends(get_db),
):
    return product_service.create_category(db, tenant.id, data)


@router.delete("/{tenant_name}/categories/{category_id}", status_code=204, summary="Delete category")
def delete_category(
    tenant_name: str,
    category_id: str,
    tenant=Depends(require_tenant_write_access),
    db: Session = Depends(get_db),
):
    product_service.delete_category(db, tenant.id, category_id)


# ─── Product Endpoints ────────────────────────────────────────────────────────

@router.get("/{tenant_name}/products", summary="List products for a tenant (with search & filter)")
def list_products(
    tenant_name: str,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    category_id: str = Query(None, description="Filter by category ID"),
    search: str = Query(None, description="Search by product name (partial match)"),
    tenant=Depends(get_tenant_and_check_access),
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    # Tenant/admin users can see inactive products; regular users only see active
    active_only = not (current_user.is_admin or current_user.is_tenant_user)
    result = product_service.list_products(
        db, tenant.id, page, page_size, category_id, search, active_only
    )
    result["items"] = [ProductResponse.model_validate(p) for p in result["items"]]
    return result


@router.get("/{tenant_name}/products/{product_id}", response_model=ProductResponse, summary="Get single product")
def get_product(
    tenant_name: str,
    product_id: str,
    tenant=Depends(get_tenant_and_check_access),
    db: Session = Depends(get_db),
):
    return product_service.get_product_or_404(db, product_id, tenant.id)


@router.post("/{tenant_name}/products", response_model=ProductResponse, status_code=201, summary="Create product")
def create_product(
    tenant_name: str,
    data: ProductCreate,
    tenant=Depends(require_tenant_write_access),
    db: Session = Depends(get_db),
):
    return product_service.create_product(db, tenant.id, data)


@router.patch("/{tenant_name}/products/{product_id}", response_model=ProductResponse, summary="Update product")
def update_product(
    tenant_name: str,
    product_id: str,
    data: ProductUpdate,
    tenant=Depends(require_tenant_write_access),
    db: Session = Depends(get_db),
):
    return product_service.update_product(db, tenant.id, product_id, data)


@router.put(
    "/{tenant_name}/products/{product_id}/quantity",
    response_model=ProductResponse,
    summary="Update product quantity"
)
def update_quantity(
    tenant_name: str,
    product_id: str,
    data: ProductQuantityUpdate,
    tenant=Depends(require_tenant_write_access),
    db: Session = Depends(get_db),
):
    return product_service.update_product_quantity(db, tenant.id, product_id, data.available_quantity)


@router.delete("/{tenant_name}/products/{product_id}", status_code=204, summary="Delete product")
def delete_product(
    tenant_name: str,
    product_id: str,
    tenant=Depends(require_tenant_write_access),
    db: Session = Depends(get_db),
):
    product_service.delete_product(db, tenant.id, product_id)