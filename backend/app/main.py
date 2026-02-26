"""
Main FastAPI application entry point.
Configures middleware, routers, and startup events.
"""
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
import logging

from app.core.config import settings
from app.core.database import create_tables
from app.routers import auth, admin, tenant, orders

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    description="""
    Multi-tenant e-commerce API with Keycloak authentication.
    
    ## Roles
    - **Admin**: Platform admin, can manage tenants and all users
    - **Tenant**: Brand manager, can manage their own products
    - **User**: Regular shopper, can browse and purchase products
    
    ## Auth
    Use the `/auth/login` endpoint to get a JWT token, then use it as Bearer token.
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ─── CORS ─────────────────────────────────────────────────────────────────────
# CONFIGURE: Update origins to match your frontend URL in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Global Exception Handlers ────────────────────────────────────────────────

@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    logger.error(f"Database error: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "A database error occurred. Please try again."},
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An unexpected error occurred."},
    )


# ─── Startup ──────────────────────────────────────────────────────────────────

@app.on_event("startup")
def startup():
    logger.info("Creating database tables...")
    create_tables()
    logger.info("Application started successfully.")


# ─── Routers ──────────────────────────────────────────────────────────────────

app.include_router(auth.router)           # /auth/...
app.include_router(admin.router)          # /admin/...
app.include_router(orders.router)         # /orders/..., /favourites/...
app.include_router(tenant.router)         # /{tenant_name}/products/..., /{tenant_name}/categories/...


@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "app": settings.APP_NAME}


@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy"}