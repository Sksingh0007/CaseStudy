"""
Pydantic schemas for request validation and response serialization.
"""
from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, List
from datetime import datetime
from app.models import RoleEnum


# ─── Pagination ──────────────────────────────────────────────────────────────

class PaginationParams(BaseModel):
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


class PaginatedResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list


# ─── Tenant Schemas ───────────────────────────────────────────────────────────

class TenantCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100, pattern=r"^[a-z0-9-]+$",
                      description="URL-safe slug, lowercase alphanumeric with hyphens")
    display_name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None


class TenantUpdate(BaseModel):
    display_name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    is_active: Optional[bool] = None


class TenantResponse(BaseModel):
    id: str
    name: str
    display_name: str
    description: Optional[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ─── User Schemas ─────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    keycloak_id: str
    username: str = Field(..., min_length=3, max_length=100)
    email: EmailStr
    role: RoleEnum = RoleEnum.USER
    tenant_id: Optional[str] = None


class UserUpdate(BaseModel):
    is_active: Optional[bool] = None
    role: Optional[RoleEnum] = None
    tenant_id: Optional[str] = None


class UserResponse(BaseModel):
    id: str
    keycloak_id: str
    username: str
    email: str
    role: RoleEnum
    is_active: bool
    tenant_id: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class UserProfileResponse(BaseModel):
    id: str
    username: str
    email: str
    role: RoleEnum
    tenant_id: Optional[str]

    class Config:
        from_attributes = True


# ─── Category Schemas ─────────────────────────────────────────────────────────

class CategoryCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    slug: str = Field(..., min_length=1, max_length=100, pattern=r"^[a-z0-9-]+$")


class CategoryResponse(BaseModel):
    id: str
    name: str
    slug: str
    tenant_id: str

    class Config:
        from_attributes = True


# ─── Product Schemas ──────────────────────────────────────────────────────────

class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    price: float = Field(..., gt=0)
    available_quantity: int = Field(..., ge=0)
    category_id: Optional[str] = None


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    price: Optional[float] = Field(None, gt=0)
    available_quantity: Optional[int] = Field(None, ge=0)
    category_id: Optional[str] = None
    is_active: Optional[bool] = None


class ProductQuantityUpdate(BaseModel):
    available_quantity: int = Field(..., ge=0)


class ProductResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    price: float
    available_quantity: int
    is_active: bool
    tenant_id: str
    category_id: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


class ProductDetailResponse(ProductResponse):
    tenant: TenantResponse
    category: Optional[CategoryResponse]

    class Config:
        from_attributes = True


# ─── Order Schemas ────────────────────────────────────────────────────────────

class OrderItemCreate(BaseModel):
    product_id: str
    quantity: int = Field(..., ge=1)


class OrderCreate(BaseModel):
    items: List[OrderItemCreate] = Field(..., min_length=1)


class OrderItemResponse(BaseModel):
    id: str
    product_id: str
    quantity: int
    unit_price: float
    subtotal: float
    product: Optional[ProductResponse] = None

    class Config:
        from_attributes = True


class OrderResponse(BaseModel):
    id: str
    user_id: str
    total_quantity: int
    total_amount: float
    status: str
    created_at: datetime
    updated_at: Optional[datetime]
    items: List[OrderItemResponse] = []

    class Config:
        from_attributes = True


# ─── Favourite Schemas ────────────────────────────────────────────────────────

class FavouriteResponse(BaseModel):
    id: str
    user_id: str
    product_id: str
    created_at: datetime
    product: Optional[ProductResponse] = None

    class Config:
        from_attributes = True


# ─── Auth Schemas ─────────────────────────────────────────────────────────────

class TokenRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    refresh_token: Optional[str] = None