# Order Management API

Asynchronous REST API for managing users, products, shopping carts, and orders in an online store.

## Features

- **Authentication** — user registration and JWT-based authentication.
- **Users** — automatic shopping cart creation on registration.
- **Products** — product creation, retrieval, updates, pagination, archiving, and restoration.
- **Shopping carts** — adding, updating, and removing products with quantity and stock validation.
- **Orders** — order creation from shopping carts, payment, cancellation, and order history.
- **Inventory management** — automatic stock deduction when an order is created and stock restoration when it is cancelled.
- **Access control** — role-based permissions for administrative product operations.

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

- Python 3.14+ (for local development)
- PostgreSQL 17+
- Docker and Docker Compose (recommended)

### Run with Docker Compose

1. Clone the repository:

```bash
git clone https://github.com/herdlich/order-management-api.git
cd order-management-api
```

2. Create the environment file:

```bash
cp .env.example .env
```

3. Configure the environment variables:

```env
DATABASE_URL=postgresql+asyncpg://user:pass@db:5432/dbname
DATABASE_TEST_URL=postgresql+asyncpg://user:pass@db:5432/test_dbname
DATABASE_MIGRATION_TEST_URL=postgresql+asyncpg://user:pass@db:5432/test_migration_dbname

JWT_SECRET_KEY=your_secret_key
JWT_ALGORITHM=HS256

POSTGRES_USER=user
POSTGRES_PASSWORD=pass
POSTGRES_DB=dbname
```

4. Build and start the application:

```bash
docker compose up --build
```

Docker Compose starts PostgreSQL and the API. Database migrations are applied automatically before the API starts.

The API is available at:

- API: http://localhost:8080
- Swagger UI: http://localhost:8080/docs
- OpenAPI schema: http://localhost:8080/openapi.json

To stop the application:

```bash
docker compose down
```

### Local Development

1. Create and activate a virtual environment:

```bash
python -m venv .venv

# Linux / macOS
source .venv/bin/activate

# Windows
.venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Configure `.env` using `.env.example`.

For local development, replace the database hostname `db` with `localhost` in `DATABASE_URL`.

Make sure the PostgreSQL database exists.

4. Apply database migrations:

```bash
alembic upgrade head
```

5. Start the development server:

```bash
uvicorn app.api.api:app --reload
```

Swagger UI: http://127.0.0.1:8000/docs

## Authentication

Authentication uses JWT Bearer tokens.

### Register

`POST /users/register`

Request body:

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

For protected endpoints, include the following header:

```http
Authorization: Bearer <access_token>
```

## API Endpoints

### Users

| Method | Endpoint | Description | Access |
|---|---|---|---|
| POST | `/users/register` | Register a user | Public |
| POST | `/users/auth` | Authenticate and obtain a JWT | Public |
| GET | `/users/auth_check` | Verify the current user | Auth |

### Products

| Method | Endpoint | Description | Access |
|---|---|---|---|
| POST | `/products` | Create a product | Admin |
| GET | `/products/page/{page_number}` | Get products (10 per page) | Public |
| GET | `/products/{product_id}` | Get a product by ID | Public |
| PATCH | `/products/{product_id}` | Update a product | Admin |
| DELETE | `/products/{product_id}` | Archive a product | Admin |
| PATCH | `/products/{product_id}/unarchive` | Restore an archived product | Admin |

### Shopping Cart

| Method | Endpoint | Description | Access |
|---|---|---|---|
| POST | `/carts/my/items` | Add a product to the cart | Auth |
| GET | `/carts/my/items` | Get cart items | Auth |
| GET | `/carts/my/cart` | Get the current cart | Auth |
| PATCH | `/carts/{cart_item_id}` | Update item quantity | Auth |
| DELETE | `/carts/{cart_item_id}` | Remove an item | Auth |

### Orders

| Method | Endpoint | Description | Access |
|---|---|---|---|
| POST | `/orders` | Create an order from the cart | Auth |
| GET | `/orders/` | Get all user orders | Auth |
| GET | `/orders/{order_id}` | Get an order by ID | Auth |
| GET | `/orders/my/{order_id}/detail` | Get order details with items | Auth |
| POST | `/orders/{order_id}/pay` | Pay for an order | Auth |
| POST | `/orders/{order_id}/cancel` | Cancel an order | Auth |

`Auth` — requires a valid JWT Bearer token.

`Admin` — requires an authenticated user with the `admin` role.

## User Roles

Newly registered users receive the `user` role by default.

To grant administrative permissions, update the user's role directly in PostgreSQL:

```sql
UPDATE users
SET role = 'admin'
WHERE username = 'alice';
```

Administrators can create, update, archive, and restore products.

## Database

PostgreSQL is used as the primary database.

Database schema changes are managed through Alembic migrations.

Apply migrations:

```bash
alembic upgrade head
```

Create a new migration:

```bash
alembic revision --autogenerate -m "migration_description"
```

## Testing

Tests are implemented using Pytest and pytest-asyncio.

Configure `DATABASE_TEST_URL` to point to a separate test database before running:

```bash
pytest
```

**Important:** Tests create and drop database tables. Do not use your development or production database for testing.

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
│   ├── security/         # JWT and password hashing
│   └── api/              # API configuration
├── tests/                # Automated tests
├── .env.example          # Environment variables template
├── Dockerfile
├── compose.yaml
├── alembic.ini
├── pyproject.toml
├── requirements.txt
└── README.md
```

## License

No license specified.
