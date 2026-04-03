# Finance Tracker API

A submission-ready Python backend assignment for a finance tracking system. The project is built with FastAPI, SQLAlchemy, and SQLite, and demonstrates transaction management, analytics, role-based behavior, validation, persistence, testing, and documentation.

## Important Evaluation Note

To avoid confusion during review:

- The application provisions only three default users on startup: `viewer_user`, `analyst_user`, and `admin_user`.
- These users exist only to make role-based testing possible without implementing a full login system.
- No financial transactions are preloaded in the real application.
- Transaction data starts empty by design and is created through the API or Swagger UI.
- The dashboard and analytics endpoints read from the live database state. If no transactions have been created yet, the dashboard will show empty states or zero-value summaries.

In short: default users are provisioned automatically, but finance data is not dummy-seeded for the real app.

## Overview

This backend models a small finance system that can power a dashboard or finance application. It supports:

- storing income and expense transactions
- filtering transactions by type, category, and date range
- generating financial summaries and analytics
- handling multiple user roles with different permissions
- basic admin-side user management

The implementation focuses on clean structure, sensible business logic, predictable API behavior, and low-friction local setup for evaluation.

## Tech Stack

- Python 3.11+
- FastAPI
- SQLAlchemy ORM
- SQLite for local development
- PostgreSQL-ready via `DATABASE_URL` for deployment
- Pydantic
- Pytest

## Why This Design

- FastAPI provides strong request validation, typed schemas, and interactive API documentation out of the box.
- SQLAlchemy keeps database access explicit and clean while allowing the app structure to scale beyond SQLite.
- SQLite makes the assignment easy to run locally without extra infrastructure.
- A service-layer approach keeps routing, validation, persistence, and business logic separated.

## Implemented Features

### 1. Financial Records Management

The system supports full CRUD for financial transactions.

Each transaction contains:

- `amount`
- `type` (`income` or `expense`)
- `category`
- `transaction_date`
- `notes`
- `created_by_id`
- timestamps for creation and update

Supported operations:

- create transaction
- list transactions
- fetch transaction by ID
- update transaction
- delete transaction
- filter by transaction type
- filter by category
- filter by start date and end date
- paginate with `skip` and `limit`

### 2. Summary and Analytics

The analytics endpoint provides:

- total income
- total expenses
- current balance
- category-wise breakdown
- monthly totals
- recent activity

This demonstrates business logic beyond simple CRUD.

### 3. User and Role Handling

The application includes lightweight role-based access control using seeded demo users and the `X-User` request header.

Supported roles:

- `viewer`
- `analyst`
- `admin`

Role behavior:

- `viewer`: can view transactions and analytics
- `analyst`: can view transactions, use filters, and access analytics
- `admin`: can create, update, delete transactions and manage users

### 4. Admin User Management

Admin-only user endpoints support:

- list users
- fetch user by ID
- create user
- update user
- delete user

Guardrails included:

- duplicate usernames are rejected
- admins cannot delete themselves
- admins cannot demote themselves from the admin role
- non-admins cannot access admin user management APIs

### 5. Validation and Error Handling

The API uses Pydantic and FastAPI validation for predictable request handling.

Examples:

- missing or unknown `X-User` returns `401 Unauthorized`
- unauthorized actions return `403 Forbidden`
- missing resources return `404 Not Found`
- invalid payloads return `422 Unprocessable Entity`
- duplicate usernames return `409 Conflict`
- invalid date ranges return a custom `422` error

## Role Matrix

| Action | Viewer | Analyst | Admin |
|---|---|---|---|
| View own user details | Yes | Yes | Yes |
| List transactions | Yes | Yes | Yes |
| Filter transactions | Yes | Yes | Yes |
| View analytics summary | Yes | Yes | Yes |
| Create transaction | No | No | Yes |
| Update transaction | No | No | Yes |
| Delete transaction | No | No | Yes |
| List users | No | No | Yes |
| Create/update/delete users | No | No | Yes |

## Project Structure

```text
app/
  api/            # FastAPI routes and dependency wiring
  core/           # Configuration
  db/             # Engine, session, base model
  models/         # SQLAlchemy models
  schemas/        # Request/response schemas
  services/       # Business logic and authorization helpers
  main.py         # Application entrypoint
  seed.py         # Default user provisioning and optional test sample data

tests/
  test_api.py     # API behavior tests

requirements.txt
pytest.ini
README.md
```

## API Endpoints

### Utility

- `GET /api/health`

### User Endpoints

- `GET /api/users/me`
- `GET /api/users`
- `GET /api/users/{user_id}`
- `POST /api/users`
- `PUT /api/users/{user_id}`
- `DELETE /api/users/{user_id}`

### Transaction Endpoints

- `GET /api/transactions`
- `GET /api/transactions/{transaction_id}`
- `POST /api/transactions`
- `PUT /api/transactions/{transaction_id}`
- `DELETE /api/transactions/{transaction_id}`

### Analytics

- `GET /api/analytics/summary`

## Default Access Users

The app provisions three default users automatically on startup. Use them via the `X-User` header.

These are not sample finance records. They are only access identities for testing role behavior.

- `viewer_user`
- `analyst_user`
- `admin_user`

Examples:

```text
X-User: viewer_user
X-User: analyst_user
X-User: admin_user
```

## Local Setup

### 1. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

### 2. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 3. Run the application

```powershell
python -m uvicorn app.main:app --reload
```

## Where To Access The App

- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI schema: `http://127.0.0.1:8000/openapi.json`
- Health check: `http://127.0.0.1:8000/api/health`

On startup the app creates `finance_tracker.db` and provisions default users only. Transactions start empty and are created through the API or Swagger UI.

If a local `finance_tracker.db` file already exists from an earlier run, previously created transactions may still be present. To test from a completely clean state, delete `finance_tracker.db` once and restart the server.

## Vercel Deployment

This project has been adjusted to work with Vercel.

### Vercel readiness

- A Vercel-compatible FastAPI entrypoint is available at `app/app.py`
- `vercel.json` is included
- Local development uses SQLite by default
- Cloud deployment uses `DATABASE_URL` when provided
- PostgreSQL is recommended for deployed environments

### Important note about persistence

Vercel supports FastAPI, but SQLite should not be used as the deployed database for this project because Vercel's serverless environment is not suitable for persistent SQLite application data.

Recommended setup:

- local development: SQLite
- Vercel deployment: external PostgreSQL

### Recommended production setup on Vercel

1. Push this project to GitHub
2. Import the repository into Vercel
3. Add a PostgreSQL integration or external hosted PostgreSQL database
4. Ensure `DATABASE_URL` is available in the Vercel project environment variables
5. Deploy the project

Official references:

- FastAPI on Vercel: https://vercel.com/docs/frameworks/backend/fastapi
- Python runtime on Vercel: https://vercel.com/docs/functions/runtimes/python
- Vercel Postgres: https://vercel.com/docs/postgres

### Required environment variables

For Vercel deployment, the key variable is:

- `DATABASE_URL` pointing to a PostgreSQL database

### Local vs deployed behavior

- Local without `DATABASE_URL`: uses SQLite file `finance_tracker.db`
- Vercel with `DATABASE_URL`: uses PostgreSQL

This keeps local setup simple while making the deployed app persistent and deployment-appropriate.

## How To Test In Swagger

1. Start the server.
2. Open `http://127.0.0.1:8000/docs`.
3. Expand an endpoint.
4. Click `Try it out`.
5. For protected routes, fill the `X-User` header field.
6. Click `Execute`.

Recommended quick demo flow:

1. `GET /api/health`
2. `GET /api/users/me` with `X-User: analyst_user`
3. `GET /api/transactions` with `X-User: analyst_user`
4. `GET /api/analytics/summary` with `X-User: analyst_user`
5. `POST /api/transactions` with `X-User: admin_user`
6. `PUT /api/transactions/{transaction_id}` with `X-User: admin_user`
7. `DELETE /api/transactions/{transaction_id}` with `X-User: admin_user`

## Recommended Reviewer Flow

If you are evaluating this assignment, this is the fastest way to verify the intended behavior:

1. Start the application and open `http://127.0.0.1:8000/docs`
2. Call `GET /api/health` to confirm the app is running
3. Call `GET /api/users/me` with `X-User: analyst_user`
4. Call `GET /api/transactions` with `X-User: analyst_user`
Expected on a clean database:
- an empty transaction list
- this is correct because finance records are not preloaded
5. Call `POST /api/transactions` with `X-User: admin_user` and create a record
6. Call `GET /api/transactions` again and confirm the new record appears
7. Call `GET /api/analytics/summary` and confirm totals update based on the created data
8. Optionally verify role restrictions:
- `viewer_user` cannot create, update, or delete transactions
- `analyst_user` can view and filter
- `admin_user` can manage transactions and users

This confirms the app is working with live persisted data rather than static UI values.

## Example API Requests

### Get current user

```bash
curl -H "X-User: analyst_user" http://127.0.0.1:8000/api/users/me
```

### List transactions

```bash
curl -H "X-User: analyst_user" http://127.0.0.1:8000/api/transactions
```

### Filter transactions

```bash
curl -H "X-User: analyst_user" "http://127.0.0.1:8000/api/transactions?type=expense&category=Rent&start_date=2026-02-01&end_date=2026-02-28"
```

### Create a transaction

```bash
curl -X POST http://127.0.0.1:8000/api/transactions \
  -H "Content-Type: application/json" \
  -H "X-User: admin_user" \
  -d "{\"amount\":\"45.50\",\"type\":\"expense\",\"category\":\"Dining\",\"transaction_date\":\"2026-04-01\",\"notes\":\"Team lunch\"}"
```

### Get analytics summary

```bash
curl -H "X-User: analyst_user" http://127.0.0.1:8000/api/analytics/summary
```

### Create a user

```bash
curl -X POST http://127.0.0.1:8000/api/users \
  -H "Content-Type: application/json" \
  -H "X-User: admin_user" \
  -d "{\"username\":\"demo_user\",\"full_name\":\"Demo User\",\"role\":\"viewer\"}"
```

## Running Tests

Run the automated test suite with:

```powershell
python -m pytest
```

Current coverage includes:

- health endpoint
- transaction listing
- analytics summary
- role restrictions
- transaction CRUD
- transaction filtering
- invalid date range handling
- missing header handling
- admin user management
- user management authorization rules

## Assumptions

- Authentication is intentionally lightweight and header-based for assignment simplicity.
- Transactions are global to the finance system rather than scoped to separate account owners.
- Currency is not modeled explicitly; all values are assumed to belong to the same currency context.
- Only default users are provisioned automatically. Transaction data is created manually through the API so the system starts without preloaded finance records.
- For deployment, a managed PostgreSQL instance is preferred over SQLite.

## Tradeoffs

- This is assessment-oriented, not production-hardened.
- The app uses seeded users instead of full authentication with passwords or tokens.
- SQLite is used for low setup overhead rather than multi-user production deployment.
- Database migrations were intentionally omitted to keep the solution focused and easy to review.

## Future Improvements

- JWT or session-based authentication
- account-level ownership of transactions
- CSV or JSON import/export
- search and sorting improvements
- richer analytics and trend reporting
- Alembic migrations
- Docker support
- CI pipeline integration

## Submission Notes

This project was built to prioritize:

- clean Python structure
- understandable business logic
- clear validation and API behavior
- practical role-based access control
- low-friction evaluation and testing

It is intentionally simple where simplicity improves clarity, and more detailed where the assignment specifically evaluates backend thinking.
