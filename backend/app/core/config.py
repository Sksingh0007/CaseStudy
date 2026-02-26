"""
Application configuration using pydantic-settings.
Environment variables can be set in .env file or OS environment.
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # App
    APP_NAME: str = "E-Commerce Multi-Tenant API"
    DEBUG: bool = True

    # Database - stored in the same folder for easy access
    DATABASE_URL: str = "sqlite:///./ecommerce.db"

    # Keycloak Configuration
    # CONFIGURE: Update these to match your Keycloak instance
    KEYCLOAK_SERVER_URL: str = "http://localhost:8080"
    KEYCLOAK_REALM: str = "ecommerce"
    KEYCLOAK_CLIENT_ID: str = "ecommerce-backend"
    KEYCLOAK_CLIENT_SECRET: str = "your-client-secret-here"  # CONFIGURE: Set from Keycloak client credentials

    # Derived Keycloak URLs (auto-computed)
    @property
    def keycloak_openid_config_url(self) -> str:
        return f"{self.KEYCLOAK_SERVER_URL}/realms/{self.KEYCLOAK_REALM}/.well-known/openid-configuration"

    @property
    def keycloak_jwks_url(self) -> str:
        return f"{self.KEYCLOAK_SERVER_URL}/realms/{self.KEYCLOAK_REALM}/protocol/openid-connect/certs"

    @property
    def keycloak_token_url(self) -> str:
        return f"{self.KEYCLOAK_SERVER_URL}/realms/{self.KEYCLOAK_REALM}/protocol/openid-connect/token"

    @property
    def keycloak_admin_url(self) -> str:
        return f"{self.KEYCLOAK_SERVER_URL}/admin/realms/{self.KEYCLOAK_REALM}"

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()