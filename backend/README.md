# MMM E-commerce Backend API

This is the backend API for the MMM E-commerce application, built with FastAPI, SQLAlchemy, and PostgreSQL.

## Features

- User Authentication (Signup, Login, Profile Management)
- Product Management (CRUD for products and categories)
- Shopping Cart Functionality
- Order Management
- Payment Integration (simulated)
- Admin Statistics and Database Seeding

## Setup and Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd mmm-backend
```

### 2. Create a Python Virtual Environment

It's recommended to use a virtual environment to manage dependencies.

```bash
python -m venv venv
source venv/bin/activate  # On Windows: .\venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Database Setup (PostgreSQL)

This project uses PostgreSQL. Ensure you have a PostgreSQL server running.

Create a new database, e.g., `mmm_db`.

### 5. Environment Variables

Create a `.env` file in the root directory of the project based on `.env.example`.

```ini
# .env
DATABASE_URL="postgresql+psycopg2://user:password@localhost:5432/mydatabase"
SECRET_KEY="YOUR_SUPER_SECRET_KEY_HERE"
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

-   `DATABASE_URL`: Your PostgreSQL connection string. Replace `user`, `password`, `localhost:5432`, and `mydatabase` with your actual database credentials.
-   `SECRET_KEY`: A strong, random string used for signing JWT tokens. You can generate one using `openssl rand -hex 32` or similar.
-   `ALGORITHM`: The algorithm used for JWT signing (e.g., `HS256`).
-   `ACCESS_TOKEN_EXPIRE_MINUTES`: How long access tokens are valid (in minutes).

### 6. Run Database Migrations (Optional, but Recommended for Production)

This project uses SQLAlchemy, and `Base.metadata.create_all(bind=engine)` is used for initial table creation on startup. For more robust schema management in production, you would typically use Alembic.

To initialize Alembic (if you want to use it):

```bash
alembic init -t async migrations
```

Then, configure `alembic.ini` and `env.py` to point to your database and `app.models.Base`.

To create initial migration:

```bash
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

### 7. Running the Application

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`.

Access the interactive API documentation (Swagger UI) at `http://localhost:8000/docs`.

### Initial Admin User

On the first startup, if no user with `admin@example.com` exists, an admin user will be created automatically:
-   **Email**: `admin@example.com`
-   **Password**: `adminpassword`

Use this user to access admin-only endpoints or to seed the database.

## API Endpoints

All endpoints are prefixed with `/api`.

### Authentication
-   `POST /api/signup`: Register a new user.
-   `POST /api/login`: Authenticate user and get JWT token.
-   `GET /api/profile`: Get current user's profile.
-   `PUT /api/profile`: Update current user's profile.

### Products
-   `GET /api/products`: List all products.
-   `GET /api/products/{product_id}`: Get a product by ID.
-   `POST /api/products`: Create a new product (Admin).
-   `PUT /api/products/{product_id}`: Update a product (Admin).
-   `DELETE /api/products/{product_id}`: Delete a product (Admin).

### Categories
-   `GET /api/categories`: List all categories.
-   `POST /api/categories`: Create a new category (Admin).

### Cart
-   `GET /api/cart`: Get user's cart.
-   `POST /api/cart`: Add item to cart.
-   `PUT /api/cart/{product_id}`: Update item quantity in cart.
-   `DELETE /api/cart/{product_id}`: Remove item from cart.

### Orders
-   `GET /api/orders`: List user's orders.
-   `GET /api/orders/{order_id}`: Get an order by ID.
-   `POST /api/orders`: Create a new order.
-   `PUT /api/orders/{order_id}`: Update an order (Admin).

### Payments
-   `POST /api/payments`: Initiate a payment.
-   `POST /api/payments/verify`: Verify a payment.

### Admin Tools
-   `GET /api/admin/stats`: Get admin statistics (Admin).
-   `POST /api/seed`: Seed database with sample data (Admin).
-   `POST /api/init-demo`: Initialize demo data (Admin).

## Development

### Running Tests (if implemented)

(Add instructions for running tests here if you implement them.)

### Linting and Formatting

(Add instructions for linting/formatting tools like Black, Flake8, etc.)

## Contributing

(Add contribution guidelines if applicable.)

## License

(Add license information.)