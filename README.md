# Aforro Backend

A complete Django REST API backend developed as part of the **Aforro Backend Developer Assignment (Round 2)**.

The project demonstrates practical backend development using Django REST Framework, PostgreSQL, Redis, Celery, Docker, database transactions, query optimization, search, autocomplete, caching, and automated testing.

## Tech Stack

- Python 3.12
- Django 6.1
- Django REST Framework
- PostgreSQL 16
- Redis 7
- Celery
- django-redis
- drf-spectacular
- django-filter
- Faker
- Docker
- Docker Compose

---

# Features

The backend implements:

- Category and Product management
- Store and Inventory management
- Transaction-safe order creation
- Inventory validation and deduction
- Rejected orders when stock is insufficient
- Optimized order listing
- Optimized inventory listing
- Product search
- Product filtering
- Product sorting
- Store-specific inventory filtering
- Product autocomplete
- Pagination
- Redis caching
- Celery asynchronous processing
- PostgreSQL database
- Seed data generation
- Dockerized development environment
- Swagger / OpenAPI documentation
- Automated tests

---

# Project Structure

```text
aforro-backend/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── celery.py
│   ├── wsgi.py
│   └── __init__.py
│
├── products/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── migrations/
│   └── tests.py
│
├── stores/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── migrations/
│   └── tests.py
│
├── orders/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── tasks.py
│   ├── migrations/
│   └── tests.py
│
├── search/
│   ├── views.py
│   ├── suggest_views.py
│   ├── serializers.py
│   ├── pagination.py
│   └── tests.py
│
├── Dockerfile
├── docker-compose.yml
├── manage.py
├── requirements.txt
├── .env
├── .gitignore
├── .dockerignore
└── README.md

Application Responsibilities
products

Responsible for:

Category model
Product model
Product-related data
stores

Responsible for:

Store model
Inventory model
Store inventory APIs
orders

Responsible for:

Order model
OrderItem model
Transaction-safe order creation
Order listing
Asynchronous order-related tasks
search

Responsible for:

Product search
Filtering
Sorting
Pagination
Product autocomplete
Data Models
Category

Fields:

name

A category can contain multiple products.

Product

Fields:

title
description
price
category
created_at

Each product belongs to a category.

Store

Fields:

name
location
Inventory

Fields:

store
product
quantity

A unique constraint ensures that a store can have at most one inventory row for a particular product.

Order

Fields:

store
status
created_at

Supported statuses:

PENDING
CONFIRMED
REJECTED
OrderItem

Fields:

order
product
quantity_requested
Setup Instructions
Prerequisites

Install:

Python 3.12+
Docker
Docker Compose
Git
Environment Variables

Create a .env file in the project root.

Example:

SECRET_KEY=your-secret-key
DEBUG=True


POSTGRES_DB=aforro
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your-password
POSTGRES_HOST=db
POSTGRES_PORT=5432


REDIS_URL=redis://redis:6379/1


CELERY_BROKER_URL=redis://redis:6379/2
CELERY_RESULT_BACKEND=redis://redis:6379/2

Do not commit .env to GitHub.

The repository uses .gitignore to prevent environment variables and secrets from being committed.

Running With Docker

Build and start all services:

docker compose up --build

The Docker Compose environment starts:

Django API
PostgreSQL
Redis
Celery worker

The Django API runs on:

http://localhost:8001/

Swagger UI:

http://localhost:8001/api/docs/

OpenAPI schema:

http://localhost:8001/api/schema/
Database Migrations

After starting Docker:

docker compose exec web python manage.py migrate
Create Superuser
docker compose exec web python manage.py createsuperuser

Django Admin:

http://localhost:8001/admin/
Generate Dummy Data

The project includes a Django management command:

docker compose exec web python manage.py seed_data

The command generates:

12 categories
1000 products
20 stores
6000 inventory records

This satisfies the assignment requirement of:

10+ categories
1000+ products
20+ stores
At least 300 products per store

The generated inventory contains 300 products per store.

API Endpoints
1. Create Order
Endpoint
POST /orders/

Creates an order for a store.

The endpoint validates inventory before modifying stock.

Request
{
    "store_id": 1,
    "items": [
        {
            "product_id": 10,
            "quantity_requested": 2
        },
        {
            "product_id": 25,
            "quantity_requested": 1
        }
    ]
}
Order Processing

The complete operation is wrapped inside:

transaction.atomic()

If all requested products have sufficient stock:

CONFIRMED

Inventory quantities are deducted.

If any product has insufficient stock:

REJECTED

No inventory is deducted.

This ensures that a partially successful order cannot leave the database in an inconsistent state.

2. Store Order Listing
Endpoint
GET /stores/{store_id}/orders/

Example:

GET /stores/1/orders/

Returns orders belonging to the specified store.

The response includes:

Order ID
Status
Created timestamp
Total number of items

Orders are sorted by newest first.

The implementation uses optimized ORM queries and aggregation to avoid unnecessary database queries and N+1 query problems.

3. Store Inventory
Endpoint
GET /stores/{store_id}/inventory/

Example:

GET /stores/1/inventory/

Returns inventory for the selected store.

The response contains:

Product title
Product price
Category name
Inventory quantity

Results are sorted alphabetically by product title.

Example response:

[
    {
        "product_title": "Apple Juice",
        "price": "120.00",
        "category_name": "Beverages",
        "quantity": 25
    },
    {
        "product_title": "Rice",
        "price": "80.00",
        "category_name": "Groceries",
        "quantity": 40
    }
]
4. Product Search
Endpoint
GET /api/search/products/

The search API supports keyword search across:

Product title
Product description
Category name
Keyword Search
GET /api/search/products/?q=apple
Category Filter
GET /api/search/products/?category=1
Price Range
GET /api/search/products/?min_price=50&max_price=500
Store Filter
GET /api/search/products/?store_id=1
In-stock Filter
GET /api/search/products/?in_stock=true
Sorting

Supported sorting options:

price
newest
relevance

Example:

GET /api/search/products/?q=apple&sort=price
Pagination

Example:

GET /api/search/products/?page=1&page_size=20

The search API returns pagination metadata.

When store_id is supplied, the API includes the corresponding inventory quantity for that store.

5. Product Autocomplete
Endpoint
GET /api/search/suggest/

Example:

GET /api/search/suggest/?q=app

Autocomplete requires a minimum of 3 characters.

The endpoint returns a maximum of 10 product titles.

Prefix matches are prioritized before general matches.

Example:

[
    "Apple Juice",
    "Apple Cider",
    "Pineapple Drink"
]

The endpoint is designed to keep the response small and fast.

Swagger / OpenAPI Documentation

Swagger UI is integrated using drf-spectacular.

Swagger UI:

http://localhost:8001/api/docs/

OpenAPI schema:

http://localhost:8001/api/schema/

Swagger UI provides an interactive interface for testing the implemented APIs.

Available endpoints include:

POST   /orders/


GET    /stores/{store_id}/orders/


GET    /stores/{store_id}/inventory/


GET    /api/search/products/


GET    /api/search/suggest/
Redis Integration

Redis is used for application caching.

The Django cache configuration uses django-redis.

Inside Docker, Redis is accessed through:

redis://redis:6379/1

The Redis database used for Celery is separate:

redis://redis:6379/2

Separating the Redis databases keeps application caching and Celery broker/result data logically isolated.

Celery Integration

Celery is configured with Redis as the message broker and result backend.

Broker:

redis://redis:6379/2

Result backend:

redis://redis:6379/2

The project includes an asynchronous order-related task:

orders.tasks.send_order_confirmation

The Celery worker is started automatically by Docker Compose:

docker compose up

The worker can also be started manually with:

celery -A config worker -l info

Celery allows potentially slow background operations such as order confirmation processing to be handled asynchronously instead of blocking the API request.

Docker Architecture

Docker Compose runs four services.

Django
aforro_web

Runs the Django development server.

0.0.0.0:8000

Mapped to:

localhost:8001
PostgreSQL
aforro_db

Uses PostgreSQL 16.

Redis
aforro_redis

Uses Redis 7 Alpine.

Celery
aforro_celery

Runs the Celery worker.

Useful Docker Commands

Start the project:

docker compose up

Build and start:

docker compose up --build

Run containers in detached mode:

docker compose up -d

Check container status:

docker compose ps

View web logs:

docker compose logs web

View Celery logs:

docker compose logs celery

View Redis logs:

docker compose logs redis

View PostgreSQL logs:

docker compose logs db

Run Django shell:

docker compose exec web python manage.py shell

Run migrations:

docker compose exec web python manage.py migrate

Run tests:

docker compose exec web python manage.py test

Stop the environment:

docker compose down
Testing

The project includes automated tests covering core order functionality.

Run all tests:

docker compose exec web python manage.py test

Run order tests:

docker compose exec web python manage.py test orders

The order test suite currently contains 5 tests and all tests pass successfully.

Example:

Found 5 test(s).


.....


----------------------------------------------------------------------
Ran 5 tests in 0.811s


OK
Database Consistency

Order creation is handled using Django database transactions.

The operation follows this approach:

Begin transaction
       |
       v
Validate store
       |
       v
Validate requested products
       |
       v
Check inventory
       |
       +---- Insufficient stock ----> REJECTED
       |                              |
       |                              v
       |                         No deduction
       |
       +---- Sufficient stock -----> Deduct inventory
                                      |
                                      v
                                  CONFIRMED
                                      |
                                      v
                                  Commit

Using transaction.atomic() ensures that inventory changes and order creation are handled as one database transaction.

If an error occurs during the transaction, the database can roll back the changes.

Query Optimization

The project uses Django ORM optimization techniques where appropriate.

Examples include:

select_related() for foreign-key relationships
prefetch_related() where applicable
Database aggregation for order item counts
Filtering at the database level
Pagination for search results
Avoiding unnecessary queries during listing operations

These approaches help reduce database round trips and avoid N+1 query patterns.

Search Design

The product search supports multi-field matching.

The search can consider:

Product title
Product description
Category name

Additional filters can be combined with the search query.

The API also supports:

Category filtering
Price filtering
Store filtering
Stock filtering
Sorting
Pagination

For relevance-based ordering, matching results can be prioritized according to the search term.

Autocomplete Design

Autocomplete is optimized for short responses.

The endpoint:

Requires at least 3 characters.
Searches product titles.
Prioritizes prefix matches.
Returns a maximum of 10 results.
Keeps the response payload small.

This approach is suitable for an autocomplete/search suggestion UI where latency is important.

Assumptions and Technical Decisions
Inventory uniqueness

A store can contain only one inventory record for a particular product.

This is enforced at the database/model level rather than relying only on application-level validation.

Order rejection

If any requested product has insufficient stock, the entire order is marked as REJECTED.

No stock is deducted from any product in the rejected order.

Transactions

Order creation and inventory deduction are performed inside a database transaction.

This prevents partial inventory updates.

Redis databases

Separate Redis database numbers are used:

Redis DB 1 → Django application cache
Redis DB 2 → Celery broker/result backend
Pagination

Pagination is used for product search to avoid returning an unnecessarily large response.

Docker networking

Services communicate using Docker Compose service names.

For example:

Django → db:5432
Django → redis:6379
Celery → redis:6379
Celery → db:5432

This is why container configuration uses:

POSTGRES_HOST=db
REDIS_URL=redis://redis:6379/1

instead of 127.0.0.1.

Scalability Considerations

The current implementation is designed as a small but production-oriented backend module.

Potential improvements for a larger production system include:

PostgreSQL indexes for frequently searched fields
PostgreSQL full-text search
Elasticsearch or OpenSearch for large-scale search
Redis caching with more granular cache invalidation
Celery task retry policies
Celery task monitoring
Horizontal scaling of Django workers
Horizontal scaling of Celery workers
Connection pooling for PostgreSQL
Production WSGI/ASGI server such as Gunicorn
Rate limiting for public APIs
Structured logging
Monitoring and metrics
API authentication and authorization
CI/CD pipelines
API Testing

The APIs can be tested through:

Swagger UI
Postman
Direct HTTP requests

Swagger provides interactive testing at:

http://localhost:8001/api/docs/
Postman Collection

A Postman collection containing the implemented APIs is included in the repository.

The collection should contain requests for:

Create Order
List Store Orders
List Store Inventory
Product Search
Product Autocomplete

Import the collection into Postman and update the base URL if required:

http://localhost:8001
Assignment Requirements Checklist
Requirement	Status
Category model	Completed
Product model	Completed
Store model	Completed
Inventory model	Completed
Order model	Completed
OrderItem model	Completed
Transaction-safe order creation	Completed
Stock validation	Completed
Order rejection handling	Completed
Order listing	Completed
Inventory listing	Completed
Product search	Completed
Product filtering	Completed
Product sorting	Completed
Search pagination	Completed
Product autocomplete	Completed
Redis integration	Completed
Celery integration	Completed
Docker Compose	Completed
PostgreSQL	Completed
Seed data command	Completed
Automated tests	Completed
Swagger / OpenAPI	Completed
README documentation	Completed
Postman collection	To be included in repository
Running the Complete Project

The simplest way to run the complete project is:

git clone <repository-url>
cd aforro-backend

Create the .env file and configure the required values.

Then:

docker compose up --build

Apply migrations:

docker compose exec web python manage.py migrate

Generate sample data:

docker compose exec web python manage.py seed_data

The API is then available at:

http://localhost:8001/

Swagger:

http://localhost:8001/api/docs/
Author

Developed as part of the Aforro Backend Developer Assignment – Round 2.


