"""
Keycloak integration for authentication and authorization.
Handles JWT token verification and role extraction.

KEYCLOAK SETUP GUIDE:
1. Create a new Realm called 'ecommerce'
2. Create a Client called 'ecommerce-backend' with:
   - Access Type: confidential
   - Valid Redirect URIs: http://localhost:3000/*
   - Web Origins: http://localhost:3000
3. Create realm roles: 'admin', 'tenant', 'user'
4. Create a Client called 'ecommerce-frontend' (public client)
5. Under Client Scopes, ensure 'roles' scope maps realm roles to token
6. Set KEYCLOAK_CLIENT_SECRET from the Credentials tab of ecommerce-backend
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
import httpx
from typing import Optional
from app.core.config import settings

security = HTTPBearer()

# Cache JWKS to avoid fetching on every request
_jwks_cache: Optional[dict] = None


async def get_jwks() -> dict:
    """Fetch and cache Keycloak public keys for JWT verification."""
    global _jwks_cache
    if _jwks_cache is None:
        async with httpx.AsyncClient() as client:
            response = await client.get(settings.keycloak_jwks_url)
            response.raise_for_status()
            _jwks_cache = response.json()
    return _jwks_cache


async def verify_token(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> dict:
    """
    Verify JWT token from Keycloak and return the decoded payload.
    Raises 401 if token is invalid or expired.
    """
    token = credentials.credentials
    try:
        jwks = await get_jwks()
        # Decode header to get key id
        header = jwt.get_unverified_header(token)
        # Find matching key
        public_key = None
        for key in jwks.get("keys", []):
            if key.get("kid") == header.get("kid"):
                public_key = key
                break

        if not public_key:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Public key not found",
            )

        payload = jwt.decode(
            token,
            public_key,
            algorithms=["RS256"],
            audience="account",  # CONFIGURE: Match your Keycloak client audience setting
            options={"verify_aud": False},  # Set to True in production with correct audience
        )
        return payload
    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}",
        )


def extract_roles(token_payload: dict) -> list[str]:
    """Extract realm roles from Keycloak token payload."""
    realm_access = token_payload.get("realm_access", {})
    return realm_access.get("roles", [])


def extract_tenant(token_payload: dict) -> Optional[str]:
    """
    Extract tenant name from token payload.
    CONFIGURE: In Keycloak, add a user attribute 'tenant' and map it to the token
    via a Protocol Mapper (User Attribute mapper) on your client.
    """
    return token_payload.get("tenant", None)


class CurrentUser:
    """Represents the currently authenticated user derived from Keycloak token."""

    def __init__(self, payload: dict):
        self.keycloak_id: str = payload.get("sub", "")
        self.username: str = payload.get("preferred_username", "")
        self.email: str = payload.get("email", "")
        self.roles: list[str] = extract_roles(payload)
        self.tenant: Optional[str] = extract_tenant(payload)
        self.payload = payload

    @property
    def is_admin(self) -> bool:
        return "admin" in self.roles

    @property
    def is_tenant_user(self) -> bool:
        return "tenant" in self.roles

    def belongs_to_tenant(self, tenant_name: str) -> bool:
        """Check if this user belongs to the given tenant."""
        return self.tenant == tenant_name or self.is_admin


async def get_current_user(
    payload: dict = Depends(verify_token),
) -> CurrentUser:
    """Dependency that returns the current authenticated user."""
    return CurrentUser(payload)


async def require_admin(
    current_user: CurrentUser = Depends(get_current_user),
) -> CurrentUser:
    """Dependency that requires the user to have admin role."""
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return current_user


async def require_tenant_or_admin(
    current_user: CurrentUser = Depends(get_current_user),
) -> CurrentUser:
    """Dependency that requires tenant or admin role."""
    if not (current_user.is_tenant_user or current_user.is_admin):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tenant or Admin access required",
        )
    return current_user


def require_tenant_access(tenant_name: str, current_user: CurrentUser):
    """
    Verify that the current user has access to the specified tenant.
    Admins can access all tenants. Tenant users can only access their own tenant.
    """
    if not current_user.is_admin and current_user.tenant != tenant_name:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Access to tenant '{tenant_name}' is not allowed",
        )