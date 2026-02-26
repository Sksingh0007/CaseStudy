"""
Test configuration with fixtures for database, app client, and auth mocking.
Tests use an in-memory SQLite database and mock Keycloak token verification.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from unittest.mock import patch, AsyncMock

from app.main import app
from app.core.database import Base, get_db
from app.models import Tenant, User, RoleEnum

# Use in-memory SQLite for tests
TEST_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_db():
    """Create all tables before each test and drop after."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    return TestClient(app)


def make_token_payload(
    sub: str = "keycloak-user-1",
    username: str = "testuser",
    email: str = "test@example.com",
    roles: list = None,
    tenant: str = None,
):
    """Build a mock Keycloak token payload."""
    payload = {
        "sub": sub,
        "preferred_username": username,
        "email": email,
        "realm_access": {"roles": roles or ["user"]},
    }
    if tenant:
        payload["tenant"] = tenant
    return payload


def mock_token(payload: dict):
    """Context manager to mock Keycloak token verification."""
    return patch("app.core.security.verify_token", new=AsyncMock(return_value=payload))


@pytest.fixture
def admin_token():
    return make_token_payload(sub="admin-kc", username="admin", email="admin@test.com", roles=["admin"])


@pytest.fixture
def user_token():
    return make_token_payload(sub="user-kc", username="shopper", email="shopper@test.com", roles=["user"])


@pytest.fixture
def tenant_token():
    return make_token_payload(
        sub="tenant-kc", username="brandadmin", email="brand@test.com",
        roles=["tenant"], tenant="brand-a"
    )


@pytest.fixture
def db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def sample_tenant(db):
    tenant = Tenant(name="brand-a", display_name="Brand A", description="Test Brand")
    db.add(tenant)
    db.commit()
    db.refresh(tenant)
    return tenant


@pytest.fixture
def sample_user(db):
    user = User(keycloak_id="user-kc", username="shopper", email="shopper@test.com", role=RoleEnum.USER)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user