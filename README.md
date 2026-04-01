# Ecommerce API

A production-ready RESTful API for a full-featured e-commerce platform built with Django and Django REST Framework. It supports product catalog management, user authentication, cart/wishlist, order processing, and Razorpay payment integration.

---

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Environment Variables](#environment-variables)
  - [Database Setup](#database-setup)
- [Running the Project](#running-the-project)
- [API Reference](#api-reference)
  - [Authentication](#authentication)
  - [Users](#users)
  - [Addresses](#addresses)
  - [Catalog](#catalog)
  - [Shopping Cart](#shopping-cart)
  - [Wishlist](#wishlist)
  - [Orders & Checkout](#orders--checkout)
  - [Payments](#payments)
- [Architecture Overview](#architecture-overview)
- [Running Tests](#running-tests)

---

## Features

- **Authentication** — JWT-based login/logout with token blacklisting, email verification, and password reset via email
- **User Management** — Custom user model (email as username), profile management, profile image uploads
- **Product Catalog** — Hierarchical categories, brands, products with variants, flexible attribute system (size, color, etc.)
- **Cart** — Per-user cart with real-time total calculation and stock validation
- **Wishlist** — Per-user wishlist for saving product catalogues
- **Orders & Checkout** — Full order lifecycle from checkout validation to confirmation
- **Payments** — Razorpay integration with payment links, callback handling, webhook verification, and COD support
- **Async Tasks** — Celery-powered background email delivery (verification, password reset)
- **Caching** — Redis-backed caching with rate limiting on sensitive endpoints
- **Soft Deletes** — All models use `is_deleted` flag instead of hard deletes
- **Filtering & Pagination** — `django-filter` filtering on products/users, 20-per-page pagination (max 100)
- **Structured Logging** — Rotating file logs + console output

---

## Tech Stack

| Layer | Technology |
| --- | --- |
| Framework | Django 5.2, Django REST Framework 3.16 |
| Database | PostgreSQL |
| Cache / Broker | Redis |
| Task Queue | Celery |
| Authentication | JWT via `djangorestframework-simplejwt` |
| Payments | Razorpay |
| Phone Validation | `django-phonenumber-field` |
| Image Handling | Pillow |
| Filtering | `django-filter` |
| Package Manager | `uv` |

---

## Project Structure

```text
ecommerce_api/
├── ecommerce_api/          # Project configuration
│   ├── settings.py
│   ├── urls.py
│   ├── celery.py
│   └── config.py           # Env variable loader
├── accounts/               # Authentication & user management
│   ├── models/
│   │   ├── user.py         # Custom User model
│   │   └── address.py
│   ├── views/
│   ├── serializers/
│   ├── services.py         # Business logic layer
│   └── tasks.py            # Async email tasks
├── catalog/                # Product catalog
│   ├── models/
│   │   ├── category.py     # Category, Attribute, AttributeValue
│   │   └── product.py      # Product, ProductCatalogue, Brand
│   ├── views/
│   ├── serializers/
│   └── filters.py
├── shopping/               # Cart & wishlist
│   ├── models/
│   │   ├── cart.py
│   │   └── wishlist.py
│   ├── views/
│   └── serializers/
├── orders/                 # Orders & payments
│   ├── models.py           # Order, OrderItem, Payment, ShippingAddress
│   ├── views/
│   ├── serializers/
│   └── mixins.py           # Checkout business logic
├── external_services/
│   └── razorpay_service.py # Razorpay client wrapper
├── utils/
│   ├── base_model.py       # Abstract UUID + timestamp base model
│   ├── base_serializer.py  # Dynamic field serializer
│   ├── exception_handler.py
│   ├── pagination.py
│   ├── permissions.py      # IsAdminOrReadOnly
│   ├── token_handler.py
│   └── validators.py
├── templates/              # Email HTML templates
├── media/                  # Uploaded files
├── logs/                   # Rotating log files
├── tests/
│   ├── apis/
│   ├── models/
│   └── factories/
└── pyproject.toml
```

---

## Getting Started

### Prerequisites

- Python 3.12+
- PostgreSQL
- Redis
- [`uv`](https://github.com/astral-sh/uv)

### Installation

```bash
# Clone the repository
git clone <repo-url>
cd ecommerce_api

# Create and activate a virtual environment
uv venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install and sync dependencies from pyproject.toml
uv sync
```

### Environment Variables

Create a `.env` file in the project root:

```env
# Django
SECRET_KEY=your-secret-key-here
FRONTEND_URL=http://localhost:3000
BASE_DOMAIN=localhost

# JWT Token Lifetimes
ACCESS_TOKEN_LIFETIME=3600        # in seconds
REFRESH_TOKEN_LIFETIME=7          # in days

# Database (PostgreSQL)
DB_NAME=ecommerce_db
DB_USER=postgres
DB_PASSWORD=yourpassword
DB_HOST=localhost
DB_PORT=5432

# Redis
REDIS_CACHE_URL=redis://localhost:6379/1

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# Email (SMTP)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=your-email@gmail.com

# Link Validity (in seconds)
ACCOUNT_VERIFICATION_LINK_VALIDITY=86400
PASSWORD_RESET_LINK_VALIDITY=3600

# Razorpay
RAZORPAY_KEY_ID=rzp_test_xxxxxxxxxxxx
RAZORPAY_SECRET=your-razorpay-secret
RAZORPAY_CALLBACK_URL=https://yourdomain.com/api/payments/callback/
RAZORPAY_LINK_EXPIRY_MINUTES=30

# Logging (optional)
MAX_LOG_FILE_SIZE=5242880   # 5MB default
LOG_BACKUP_COUNT=3
```

### Database Setup

```bash
# Apply migrations
python manage.py migrate

# Create a superuser
python manage.py createsuperuser
```

---

## Running the Project

Start all services:

```bash
# 1. Django development server
python manage.py runserver

# 2. Celery worker (in a separate terminal)
celery -A ecommerce_api worker --loglevel=info

# 3. Redis must be running (if not already)
redis-server
```

---

## API Reference

All endpoints are prefixed with `/api/`. Protected endpoints require the header:

```text
Authorization: Bearer <access_token>
```

---

### Authentication

| Method | Endpoint | Auth | Description |
| ------ | -------- | ---- | ----------- |
| POST | `/api/auth/register/` | Public | Register a new user |
| GET | `/api/auth/verify-user/<token>/` | Public | Verify email with token from email |
| POST | `/api/auth/login/` | Public | Login, returns access + refresh tokens |
| POST | `/api/auth/logout/` | Required | Blacklist refresh token |
| POST | `/api/auth/token-refresh/` | Public | Get new access token via refresh token |
| POST | `/api/auth/password-reset/` | Public | Send password reset email |
| POST | `/api/auth/password-reset-confirm/` | Public | Confirm password reset with token |
| PUT | `/api/auth/update-password/` | Required | Update password (authenticated) |

---

### Users

| Method | Endpoint | Auth | Description |
| ------ | -------- | ---- | ----------- |
| GET | `/api/users/me/` | Required | Get current user profile |
| PUT/PATCH | `/api/users/me/` | Required | Update current user profile |
| DELETE | `/api/users/me/` | Required | Soft-delete current user account |
| PATCH | `/api/users/me/profile-image/` | Required | Update profile image |
| GET | `/api/users/` | Admin only | List all users |
| GET | `/api/users/<id>/` | Admin only | Retrieve a specific user |

---

### Addresses

| Method | Endpoint | Auth | Description |
| ------ | -------- | ---- | ----------- |
| GET | `/api/addresses/` | Required | List user's addresses |
| POST | `/api/addresses/` | Required | Create a new address |
| GET | `/api/addresses/<id>/` | Required | Retrieve an address |
| PUT/PATCH | `/api/addresses/<id>/` | Required | Update an address |
| DELETE | `/api/addresses/<id>/` | Required | Delete an address |

---

### Catalog

#### Categories

| Method | Endpoint | Auth | Description |
| ------ | -------- | ---- | ----------- |
| GET | `/api/categories/` | Public | List all categories |
| POST | `/api/categories/` | Admin | Create a category |
| GET | `/api/categories/<id>/` | Public | Retrieve a category |
| PUT/PATCH | `/api/categories/<id>/` | Admin | Update a category |
| DELETE | `/api/categories/<id>/` | Admin | Delete a category |

#### Brands

| Method | Endpoint | Auth | Description |
| ------ | -------- | ---- | ----------- |
| GET | `/api/brands/` | Public | List all brands |
| POST | `/api/brands/` | Admin | Create a brand |
| GET | `/api/brands/<id>/` | Public | Retrieve a brand |
| PUT/PATCH | `/api/brands/<id>/` | Admin | Update a brand |
| DELETE | `/api/brands/<id>/` | Admin | Delete a brand |

#### Attributes

| Method | Endpoint | Auth | Description |
| ------ | -------- | ---- | ----------- |
| GET | `/api/attributes/` | Public | List all attributes |
| POST | `/api/attributes/` | Admin | Create an attribute |
| GET | `/api/attributes/<id>/` | Public | Retrieve an attribute |
| PUT/PATCH | `/api/attributes/<id>/` | Admin | Update an attribute |
| DELETE | `/api/attributes/<id>/` | Admin | Delete an attribute |
| GET | `/api/attributes/<id>/values/` | Public | List values for an attribute |
| POST | `/api/attributes/<id>/values/` | Admin | Create a value for an attribute |
| GET | `/api/attributes/<id>/values/<vid>/` | Public | Retrieve a specific value |
| PUT/PATCH | `/api/attributes/<id>/values/<vid>/` | Admin | Update a value |
| DELETE | `/api/attributes/<id>/values/<vid>/` | Admin | Delete a value |

#### Category Attributes

| Method | Endpoint | Auth | Description |
| ------ | -------- | ---- | ----------- |
| GET | `/api/category-attributes/` | Public | List category-attribute mappings |
| POST | `/api/category-attributes/` | Admin | Link an attribute to a category |
| GET | `/api/category-attributes/<id>/` | Public | Retrieve a mapping |
| PUT/PATCH | `/api/category-attributes/<id>/` | Admin | Update a mapping |
| DELETE | `/api/category-attributes/<id>/` | Admin | Remove a mapping |

#### Product Catalogues

| Method | Endpoint | Auth | Description |
| ------ | -------- | ---- | ----------- |
| GET | `/api/productcatalogues/` | Public | List product catalogues (filterable) |
| POST | `/api/productcatalogues/` | Admin | Create a product catalogue |
| GET | `/api/productcatalogues/<id>/` | Public | Retrieve a product catalogue |
| PUT/PATCH | `/api/productcatalogues/<id>/` | Admin | Update a product catalogue |
| DELETE | `/api/productcatalogues/<id>/` | Admin | Delete a product catalogue |

#### Products (Variants)

| Method | Endpoint | Auth | Description |
| ------ | -------- | ---- | ----------- |
| GET | `/api/products/` | Public | List products (filterable by category, brand, price, etc.) |
| POST | `/api/products/` | Admin | Create a product variant |
| GET | `/api/products/<id>/` | Public | Retrieve a product |
| PUT/PATCH | `/api/products/<id>/` | Admin | Update a product |
| DELETE | `/api/products/<id>/` | Admin | Delete a product |

---

### Shopping Cart

| Method | Endpoint | Auth | Description |
| ------ | -------- | ---- | ----------- |
| GET | `/api/cart/` | Required | Get current user's cart with totals |
| POST | `/api/cart/items/` | Required | Add item to cart |
| PUT/PATCH | `/api/cart/items/<id>/` | Required | Update cart item quantity |
| DELETE | `/api/cart/items/<id>/` | Required | Remove item from cart |

---

### Wishlist

| Method | Endpoint | Auth | Description |
| ------ | -------- | ---- | ----------- |
| GET | `/api/wishlist/` | Required | Get current user's wishlist |
| POST | `/api/wishlist/add/` | Required | Add product catalogue to wishlist |
| POST | `/api/wishlist/remove/` | Required | Remove product catalogue from wishlist |

---

### Orders & Checkout

| Method | Endpoint | Auth | Description |
| ------ | -------- | ---- | ----------- |
| GET | `/api/orders/` | Required | List user's orders |
| GET | `/api/orders/<id>/` | Required | Retrieve an order |
| POST | `/api/checkout/` | Required | Validate cart and calculate order total |
| POST | `/api/checkout/confirm/` | Required | Confirm order and select payment method |

---

### Payments

| Method | Endpoint | Auth | Description |
| ------ | -------- | ---- | ----------- |
| GET | `/api/payments/callback/` | Public | Razorpay payment callback handler |
| POST | `/api/payments/webhook/` | Public | Razorpay webhook for payment status events |
| POST | `/api/payments/retry/` | Required | Retry payment for a failed/pending order |

---

## Architecture Overview

### Authentication Flow

1. User registers → email verification link sent via Celery async task
2. User clicks link → account activated
3. User logs in → receives short-lived access token + long-lived refresh token
4. Access token sent as `Authorization: Bearer <token>` on each request
5. On logout, refresh token is blacklisted via `simplejwt.token_blacklist`
6. Password reset follows the same email link pattern with expiry enforcement

### Checkout & Payment Flow

```text
POST /api/checkout/          → Validate cart (stock, prices), return order summary
POST /api/checkout/confirm/  → Create Order from cart, clear cart
    ├── COD selected          → Order confirmed immediately
    └── Online selected       → Razorpay payment link created and returned
         └── User pays
              ├── GET /api/payments/callback/   → Razorpay redirects here after payment
              └── POST /api/payments/webhook/   → Razorpay confirms payment server-side
POST /api/payments/retry/    → Generate new payment link for failed/pending order
```

### Key Design Patterns

| Pattern | Location | Purpose |
| --- | --- | --- |
| Service layer | `accounts/services.py`, `external_services/razorpay_service.py` | Isolate business logic from views |
| Base model | `utils/base_model.py` | UUID PKs, `created_at`, `updated_at`, `is_deleted` on all models |
| Dynamic serializer | `utils/base_serializer.py` | Callers can request specific fields via query params |
| Custom exception handler | `utils/exception_handler.py` | Standardized error response envelope |
| Checkout mixin | `orders/mixins.py` | Reusable checkout validation and order creation logic |

---

## Running Tests

```bash
python manage.py test tests/
```

Tests are organized under `tests/` into:

- `tests/apis/` — API-level integration tests
- `tests/models/` — Model unit tests
- `tests/factories/` — Factory Boy factories for generating test data
