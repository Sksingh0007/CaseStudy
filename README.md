# 🛒 E-Commerce Multi-Tenant Platform

A full-stack e-commerce application with multi-tenancy support, built with **FastAPI**, **React + Vite**, **SQLAlchemy**, and **Keycloak** for authentication.

---

## Architecture

```
ecommerce/
├── backend/               # FastAPI application
│   ├── app/
│   │   ├── core/          # Config, database, security (Keycloak)
│   │   ├── models/        # SQLAlchemy ORM models
│   │   ├── schemas/       # Pydantic request/response schemas
│   │   ├── routers/       # API route handlers
│   │   │   ├── auth.py    # Login, token refresh, /me
│   │   │   ├── admin.py   # Platform admin endpoints
│   │   │   ├── tenant.py  # /{tenant}/products, /{tenant}/categories
│   │   │   └── orders.py  # Orders and favourites
│   │   ├── services/      # Business logic layer
│   │   └── tests/         # Unit tests
│   ├── ecommerce.db       # SQLite database (auto-created)
│   └── requirements.txt
├── frontend/              # React + Vite application
│   └── src/
│       ├── components/    # Reusable UI components
│       ├── context/       # Auth and Cart context providers
│       ├── pages/         # Page-level components
│       └── services/      # API client and service functions
├── keycloak/
│   └── realm-export.json  # Pre-configured Keycloak realm
└── docker-compose.yml
```

---

## Quick Start

### Option 1: Docker Compose (recommended)

```bash
# Start all services
docker-compose up --build

# Services:
# - Keycloak: http://localhost:8080
# - Backend API: http://localhost:8000
# - Frontend: http://localhost:3000
# - API Docs: http://localhost:8000/docs
```

After startup, follow the **Keycloak Setup** steps below.

### Option 2: Manual Setup

**Backend:**
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env   # Edit with your Keycloak settings
uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
cp .env.example .env   # Edit with your Keycloak URL
npm run dev
```

---

## Keycloak Setup

1. **Access Keycloak admin**: http://localhost:8080/admin (admin / admin)

2. **The `ecommerce` realm is auto-imported** from `keycloak/realm-export.json` with:
   - Realm roles: `admin`, `tenant`, `user`
   - Public client: `ecommerce-frontend`
   - Confidential client: `ecommerce-backend`

3. **Get the client secret**:
   - Go to: Clients → `ecommerce-backend` → Credentials
   - Copy the Secret
   - Update `KEYCLOAK_CLIENT_SECRET` in `backend/.env`

4. **Create your first admin user**:
   - Users → Add User → fill details → Save
   - Credentials tab → Set Password
   - Role Mappings → Assign `admin` realm role

5. **Create a tenant user**:
   - Create user → Set Password
   - Role Mappings → Assign `tenant` realm role
   - Attributes → Add `tenant` = `your-brand-slug`
   - (The `tenant` attribute is mapped to JWT via the protocol mapper)

---

## API Overview

All endpoints require a Bearer token from Keycloak (use `/auth/login` or frontend flow).

### Auth
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/login` | Login (returns JWT) |
| POST | `/auth/refresh` | Refresh token |
| GET  | `/auth/me` | Current user profile |

### Admin (requires `admin` role)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET/POST | `/admin/tenants` | List / create tenants |
| PATCH/DELETE | `/admin/tenants/{name}` | Update / delete tenant |
| GET/POST | `/admin/users` | List / create users |
| PATCH/DELETE | `/admin/users/{id}` | Update / delete user |

### Tenant-scoped (requires `tenant` or `admin` role for write)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/{tenant}/products` | List products (search + category filter) |
| POST | `/{tenant}/products` | Create product |
| PATCH | `/{tenant}/products/{id}` | Update product |
| PUT | `/{tenant}/products/{id}/quantity` | Update inventory |
| DELETE | `/{tenant}/products/{id}` | Delete product |
| GET/POST/DELETE | `/{tenant}/categories` | Category management |

### User (any authenticated user)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/orders` | Create order |
| GET | `/orders` | Order history (paginated) |
| GET | `/orders/{id}` | Single order |
| POST | `/favourites/{product_id}` | Toggle favourite |
| GET | `/favourites` | List favourites |

---

## Running Tests

```bash
cd backend
pytest -v
```

Tests use an in-memory SQLite database and mock Keycloak token verification — no running Keycloak needed.

---

## Permissions Summary

| Action | Admin | Tenant | User |
|--------|-------|--------|------|
| Manage tenants | ✅ | ❌ | ❌ |
| Manage users | ✅ | ❌ | ❌ |
| Create/edit products (own tenant) | ✅ | ✅ | ❌ |
| Create/edit products (other tenant) | ✅ | ❌ | ❌ |
| View products | ✅ | ✅ | ✅ |
| Place orders | ✅ | ✅ | ✅ |
| Favourite products | ✅ | ✅ | ✅ |

---

## Database Models

- **Tenant** — Brand/store on the platform
- **User** — Platform user with Keycloak integration  
- **Category** — Product category (per tenant)
- **Product** — Item for sale (per tenant, per category)
- **Order** — User's purchase (contains items, totals)
- **OrderItem** — Single product+quantity in an order
- **FavouriteProduct** — User's saved products (bonus feature)