# Order Management API

Asynchronous REST API for managing users, products, shopping carts, and orders in an online store.

## Features

- **Authentication** — user registration and JWT-based authentication.
- **Users** — user management, roles, and automatic cart creation.
- **Products** — product creation, retrieval, updates, pagination, archiving, and restoration.
- **Shopping carts** — adding, updating, and removing products with quantity validation.
- **Orders** — order creation, payment status management, cancellation, and order history.
- **Inventory management** — automatic stock deduction on order creation and stock restoration on cancellation.
- **Access control** — role-based permissions for administrative operations.

## Tech Stack

- Python 3.14
- FastAPI
- PostgreSQL 17
- SQLAlchemy 2 (async)
- Alembic
- Pydantic v2
- PyJWT
- Docker & Docker Compose
- Pytest

## Getting Started

### Requirements

- Docker
- Docker Compose v2

### Installation

Clone the repository:

```bash
git clone https://github.com/herdlich/order-management-api.git
cd order-management-api
```

Create the environment file:

```bash
cp .env.example .env
```

Configure the environment variables in `.env`:

```env
DATABASE_URL=postgresql+asyncpg://user:pass@db:5432/dbname
DATABASE_TEST_URL=postgresql+asyncpg://user:pass@db:5432/test_dbname
DATABASE_MIGRATION_TEST_URL=postgresql+asyncpg://user:pass@db:5432/test_migration_dbname

JWT_SECRET_KEY=your_secret_key
JWT_ALGORITHM=HS256

POSTGRES_USER=user
POSTGRES_PASSWORD=pass
POSTGRES_DB=dbname
POSTGRES_TEST_DB=test_dbname
```

Use a secure value for `JWT_SECRET_KEY`. Keep database credentials consistent across the environment variables.

### Run with Docker Compose

Build and start the application:

```bash
docker compose up --build -d api
```

Docker Compose automatically starts the PostgreSQL dependency and applies Alembic migrations before launching the API.

### Docker Commands

```bash
# Check running containers
docker compose ps

# View all logs
docker compose logs -f

# View API logs
docker compose logs -f api

# View database logs
docker compose logs -f db

# Restart API
docker compose restart api

# Rebuild and restart the application
docker compose up --build -d api

# Stop all containers
docker compose down

# Stop containers and remove database volumes
docker compose down -v
```

**Warning:** `docker compose down -v` permanently deletes PostgreSQL data.

## API Documentation

Once the application is running:

| Resource | URL |
|---|---|
| API | http://localhost:8080 |
| Swagger UI | http://localhost:8080/docs |
| OpenAPI Schema | http://localhost:8080/openapi.json |

## Authentication

The API uses JWT Bearer authentication.

### Register

`POST /users/register`

```json
{
  "username": "alice",
  "email": "alice@example.com",
  "password": "your_password"
}
```

### Login

`POST /users/auth`

Uses `application/x-www-form-urlencoded`:

```text
username=alice
password=your_password
```

Response:

```json
{
  "access_token": "your_access_token",
  "token_type": "bearer"
}
```

Access tokens expire after 2 hours.

For protected endpoints, provide the token:

```http
Authorization: Bearer <access_token>
```

## API Endpoints

### Users

| Method | Endpoint | Description | Access |
|---|---|---|---|
| POST | `/users/register` | Register a user | Public |
| POST | `/users/auth` | Authenticate and obtain JWT | Public |
| GET | `/users/auth_check` | Verify current user | Auth |

### Products

| Method | Endpoint | Description | Access |
|---|---|---|---|
| POST | `/products` | Create a product | Admin |
| GET | `/products/page/{page_number}` | Get products (10 per page) | Public |
| GET | `/products/{product_id}` | Get product by ID | Public |
| PATCH | `/products/{product_id}` | Update a product | Admin |
| DELETE | `/products/{product_id}` | Archive a product | Admin |
| PATCH | `/products/{product_id}/unarchive` | Restore an archived product | Admin |

### Shopping Cart

| Method | Endpoint | Description | Access |
|---|---|---|---|
| POST | `/carts/my/items` | Add a product to the cart | Auth |
| GET | `/carts/my/items` | Get cart items | Auth |
| GET | `/carts/my/cart` | Get current cart | Auth |
| PATCH | `/carts/{cart_item_id}` | Update item quantity | Auth |
| DELETE | `/carts/{cart_item_id}` | Remove an item | Auth |

### Orders

| Method | Endpoint | Description | Access |
|---|---|---|---|
| POST | `/orders` | Create an order from the cart | Auth |
| GET | `/orders/` | Get all user orders | Auth |
| GET | `/orders/{order_id}` | Get order by ID | Auth |
| GET | `/orders/my/{order_id}/detail` | Get order details with items | Auth |
| POST | `/orders/{order_id}/pay` | Pay for an order | Auth |
| POST | `/orders/{order_id}/cancel` | Cancel an order | Auth |

`Public` — no authentication required.

`Auth` — requires a valid JWT Bearer token.

`Admin` — requires an authenticated user with the `admin` role.

## User Roles

New users receive the `user` role by default.

To grant administrative permissions, connect to PostgreSQL:

```bash
docker compose exec db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"'
```

Execute:

```sql
UPDATE users
SET role = 'admin'
WHERE username = 'alice';
```

Administrators can create, update, archive, and restore products.

## Database Migrations

Database schema changes are managed through Alembic.

Migrations are applied automatically when the API container starts.

To apply migrations manually:

```bash
docker compose exec api alembic upgrade head
```

## Testing

Tests are implemented using Pytest and pytest-asyncio.

Run tests inside the API container:

```bash
docker compose exec api pytest
```

Configure `DATABASE_TEST_URL` to point to a dedicated test database before running tests.

**Important:** Tests create and drop database tables. Never use a production or development database for testing.

## Project Structure

```text
order-management-api/
├── alembic/              # Database migrations
├── app/
│   ├── api/              # FastAPI application and dependencies
│   ├── db/               # Database configuration
│   ├── exceptions/       # Application exceptions
│   ├── features/
│   │   ├── users/        # User management and authentication
│   │   ├── products/     # Product management
│   │   ├── carts/        # Shopping carts
│   │   ├── cart_items/   # Cart items
│   │   └── orders/       # Order management
│   └── security/         # JWT and password hashing
├── tests/                # Automated tests
├── .env.example          # Environment variables template
├── Dockerfile
├── compose.yaml
├── alembic.ini
├── pyproject.toml
├── requirements.txt
└── README.md
```
