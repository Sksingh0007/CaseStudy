"""
Database models using SQLAlchemy ORM.
All models are defined here with proper relationships and constraints.
"""
import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, Float, Boolean, DateTime,
    ForeignKey, UniqueConstraint, Text, Enum as SQLEnum
)
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum


def generate_uuid() -> str:
    return str(uuid.uuid4())


class RoleEnum(str, enum.Enum):
    ADMIN = "admin"
    TENANT = "tenant"
    USER = "user"


class Tenant(Base):
    """Represents a brand/tenant on the platform."""
    __tablename__ = "tenants"

    id = Column(String, primary_key=True, default=generate_uuid)
    name = Column(String(100), unique=True, nullable=False, index=True)  # Unique tenant slug used in URLs
    display_name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    users = relationship("User", back_populates="tenant", cascade="all, delete-orphan")
    products = relationship("Product", back_populates="tenant", cascade="all, delete-orphan")


class User(Base):
    """
    Platform user. Can be a regular user, tenant admin, or platform admin.
    Keycloak manages authentication; we store profile and authorization data here.
    """
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=generate_uuid)
    keycloak_id = Column(String, unique=True, nullable=False, index=True)  # Sub claim from Keycloak JWT
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(200), unique=True, nullable=False)
    role = Column(SQLEnum(RoleEnum), default=RoleEnum.USER, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Tenant association (null for platform admins and regular users without tenant)
    tenant_id = Column(String, ForeignKey("tenants.id", ondelete="SET NULL"), nullable=True)
    tenant = relationship("Tenant", back_populates="users")

    # Relationships
    orders = relationship("Order", back_populates="user", cascade="all, delete-orphan")
    favourite_products = relationship("FavouriteProduct", back_populates="user", cascade="all, delete-orphan")


class Category(Base):
    """Product category for filtering."""
    __tablename__ = "categories"

    id = Column(String, primary_key=True, default=generate_uuid)
    name = Column(String(100), nullable=False)
    slug = Column(String(100), nullable=False, index=True)
    tenant_id = Column(String, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)

    # Each category name is unique per tenant
    __table_args__ = (UniqueConstraint("slug", "tenant_id", name="uq_category_slug_tenant"),)

    tenant = relationship("Tenant")
    products = relationship("Product", back_populates="category")


class Product(Base):
    """Product belonging to a specific tenant/brand."""
    __tablename__ = "products"

    id = Column(String, primary_key=True, default=generate_uuid)
    name = Column(String(200), nullable=False, index=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False)
    available_quantity = Column(Integer, default=0, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Foreign keys
    tenant_id = Column(String, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    category_id = Column(String, ForeignKey("categories.id", ondelete="SET NULL"), nullable=True)

    # Relationships
    tenant = relationship("Tenant", back_populates="products")
    category = relationship("Category", back_populates="products")
    order_items = relationship("OrderItem", back_populates="product")
    favourited_by = relationship("FavouriteProduct", back_populates="product", cascade="all, delete-orphan")


class Order(Base):
    """
    An order placed by a user.
    Contains multiple order items, with total quantity and amount computed.
    """
    __tablename__ = "orders"

    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    total_quantity = Column(Integer, default=0, nullable=False)
    total_amount = Column(Float, default=0.0, nullable=False)
    status = Column(String(50), default="pending", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="orders")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")


class OrderItem(Base):
    """Individual item within an order."""
    __tablename__ = "order_items"

    id = Column(String, primary_key=True, default=generate_uuid)
    order_id = Column(String, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(String, ForeignKey("products.id", ondelete="RESTRICT"), nullable=False)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Float, nullable=False)  # Price at time of purchase (snapshot)
    subtotal = Column(Float, nullable=False)    # quantity * unit_price

    # Relationships
    order = relationship("Order", back_populates="items")
    product = relationship("Product", back_populates="order_items")


class FavouriteProduct(Base):
    """Tracks users' favourite products (bonus feature)."""
    __tablename__ = "favourite_products"

    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(String, ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # A user can only favourite a product once
    __table_args__ = (UniqueConstraint("user_id", "product_id", name="uq_user_product_favourite"),)

    user = relationship("User", back_populates="favourite_products")
    product = relationship("Product", back_populates="favourited_by")