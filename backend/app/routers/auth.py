"""
Authentication router.
Proxies login requests to Keycloak and handles user auto-registration.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import httpx
from app.core.database import get_db
from app.core.config import settings
from app.core.security import get_current_user, CurrentUser
from app.schemas import TokenRequest, TokenResponse, UserProfileResponse
from app.services.user_service import get_or_create_user

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=TokenResponse, summary="Login via Keycloak")
async def login(credentials: TokenRequest, db: Session = Depends(get_db)):
    """
    Authenticate with Keycloak using username and password.
    Returns JWT access token for use in subsequent requests.
    
    For tenant login, the tenant domain is enforced by Keycloak groups/attributes.
    """
    async with httpx.AsyncClient() as client:
        response = await client.post(
            settings.keycloak_token_url,
            data={
                "grant_type": "password",
                "client_id": settings.KEYCLOAK_CLIENT_ID,
                "client_secret": settings.KEYCLOAK_CLIENT_SECRET,
                "username": credentials.username,
                "password": credentials.password,
                "scope": "openid profile email",
            },
        )

    if response.status_code != 200:
        error_data = response.json()
        detail = error_data.get("error_description", "Authentication failed")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail)

    token_data = response.json()
    return TokenResponse(
        access_token=token_data["access_token"],
        token_type="bearer",
        expires_in=token_data.get("expires_in", 3600),
        refresh_token=token_data.get("refresh_token"),
    )


@router.post("/refresh", response_model=TokenResponse, summary="Refresh access token")
async def refresh_token(refresh_token: str):
    """Refresh an expired access token using the refresh token."""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            settings.keycloak_token_url,
            data={
                "grant_type": "refresh_token",
                "client_id": settings.KEYCLOAK_CLIENT_ID,
                "client_secret": settings.KEYCLOAK_CLIENT_SECRET,
                "refresh_token": refresh_token,
            },
        )
    if response.status_code != 200:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token refresh failed")

    token_data = response.json()
    return TokenResponse(
        access_token=token_data["access_token"],
        token_type="bearer",
        expires_in=token_data.get("expires_in", 3600),
        refresh_token=token_data.get("refresh_token"),
    )


@router.get("/me", response_model=UserProfileResponse, summary="Get current user profile")
async def get_me(
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get the profile of the currently authenticated user. Auto-creates user record on first login."""
    user = get_or_create_user(db, current_user.keycloak_id, current_user.username, current_user.email)
    return user