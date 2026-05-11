# Neighborhood Library Service

A full-stack library management app — FastAPI + PostgreSQL backend, Next.js frontend.

## Tech Stack
| Layer    | Tech                              |
|----------|-----------------------------------|
| Backend  | Python 3.11, FastAPI, SQLAlchemy  |
| Database | PostgreSQL 15                     |
| Frontend | Next.js 14, React, Tailwind CSS   |
| DevOps   | Docker Compose                    |

---

## Quickstart (Docker Compose — recommended)

```bash
# 1. Clone / enter the project
cd book_library

# 2. Start all services (postgres + backend + frontend)
docker-compose up --build

# 3. Open the app
#   Frontend → http://localhost:3000
#   API docs  → http://localhost:8000/docs
```

Database migrations run automatically on backend startup (`alembic upgrade head`).

---

## Manual Local Development

### Backend

```bash
cd backend

# Create virtual env
python -m venv .venv && source .venv/bin/activate

# Install deps
pip install -r requirements.txt

# Set environment variable (or create .env)
export DATABASE_URL=postgresql://library_user:library_pass@localhost:5432/library

# Run migrations
alembic upgrade head

# Start server (hot-reload)
uvicorn app.main:app --reload
# → http://localhost:8000
```

### Frontend

```bash
cd frontend

npm install

# Set env var (or create .env.local)
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

npm run dev
# → http://localhost:3000
```

---

## Environment Variables

### Backend
| Variable           | Default | Description                          |
|--------------------|---------|--------------------------------------|
| `DATABASE_URL`     | —       | PostgreSQL connection string (required)|
| `FINE_RATE_PER_DAY`| `0.50`  | Fine in $ per overdue day            |
| `LOAN_PERIOD_DAYS` | `14`    | Days before a borrowed book is due   |

### Frontend
| Variable               | Default                   | Description        |
|------------------------|---------------------------|--------------------|
| `NEXT_PUBLIC_API_URL`  | `http://localhost:8000`   | Backend base URL   |

---

## API Reference

Interactive docs available at **http://localhost:8000/docs** (Swagger UI).

### Books
| Method | Endpoint             | Description                         |
|--------|----------------------|-------------------------------------|
| GET    | `/api/books`         | List books (search, pagination)     |
| POST   | `/api/books`         | Create a book                       |
| GET    | `/api/books/{id}`    | Get book detail                     |
| PUT    | `/api/books/{id}`    | Update book                         |
| DELETE | `/api/books/{id}`    | Soft-delete book                    |

### Members
| Method | Endpoint                       | Description                      |
|--------|--------------------------------|----------------------------------|
| GET    | `/api/members`                 | List members (search, pagination)|
| POST   | `/api/members`                 | Create member                    |
| GET    | `/api/members/{id}`            | Get member detail                |
| PUT    | `/api/members/{id}`            | Update member                    |
| DELETE | `/api/members/{id}`            | Soft-delete member               |
| GET    | `/api/members/{id}/borrowings` | Member's borrowing history       |

### Borrowings
| Method | Endpoint                        | Description                  |
|--------|---------------------------------|------------------------------|
| GET    | `/api/borrowings`               | List (filter by status/member/book)|
| POST   | `/api/borrowings`               | Borrow a book                |
| GET    | `/api/borrowings/{id}`          | Get borrow detail            |
| PUT    | `/api/borrowings/{id}/return`   | Return a book                |
| GET    | `/api/borrowings/overdue`       | List all overdue records     |

---

## Sample curl Commands

```bash
# Health check
curl http://localhost:8000/api/health

# Create a book
curl -X POST http://localhost:8000/api/books \
  -H "Content-Type: application/json" \
  -d '{"title":"The Pragmatic Programmer","author":"David Thomas","total_copies":3}'

# Create a member
curl -X POST http://localhost:8000/api/members \
  -H "Content-Type: application/json" \
  -d '{"name":"Alice Smith","email":"alice@example.com"}'

# Borrow book id=1 for member id=1
curl -X POST http://localhost:8000/api/borrowings \
  -H "Content-Type: application/json" \
  -d '{"book_id":1,"member_id":1}'

# Return borrowing id=1
curl -X PUT http://localhost:8000/api/borrowings/1/return

# List overdue borrowings
curl http://localhost:8000/api/borrowings/overdue

# Search books
curl "http://localhost:8000/api/books?search=pragmatic&limit=5"
```

---

## Running Tests

```bash
cd backend

# Install runtime + dev dependencies
pip install -r requirements.txt -r requirements-dev.txt

# Run all tests (SQLite in-memory, no PostgreSQL needed)
pytest

# With coverage report
pytest --cov=app --cov-report=term-missing
```

Tests cover: CRUD for books/members, borrow/return flow, all error paths (409 conflicts,
404 not-found, 400 validation), overdue detection, fine calculation, and pagination.

---

## Protocol Buffers (Service Interface)

The file `backend/proto/library.proto` defines the full service interface as Protobuf messages
and RPC service definitions for `BookService`, `MemberService`, and `BorrowingService`.

This serves as a language-agnostic contract for the API. To compile (optional):

```bash
pip install grpcio-tools
python -m grpc_tools.protoc -I./proto --python_out=./proto --grpc_python_out=./proto proto/library.proto
```

The running service uses REST/JSON (FastAPI) rather than gRPC, per the assignment note
("use REST if you are not comfortable with gRPC web").

---

## Sample Client Script

A Python script that demonstrates the full borrow/return flow against a live server:

```bash
pip install requests
python scripts/sample_client.py --base-url http://localhost:8000
```

---

## Project Structure

```
book_library/
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI app entry point
│   │   ├── config.py          # Settings (env vars)
│   │   ├── database.py        # SQLAlchemy session
│   │   ├── models/            # ORM models (Book, Member, BorrowingRecord)
│   │   ├── schemas/           # Pydantic request/response schemas
│   │   ├── routers/           # API route handlers
│   │   └── services/          # Business logic
│   ├── alembic/               # DB migrations
│   ├── proto/library.proto    # Protobuf service interface definition
│   ├── tests/                 # pytest unit tests
│   ├── .env.example
│   ├── requirements.txt
│   └── requirements-dev.txt   # test dependencies
├── frontend/
│   ├── src/
│   │   ├── app/               # Next.js pages (dashboard, books, members, borrowings)
│   │   ├── components/        # Reusable UI (modals)
│   │   └── lib/api.ts         # Typed API client
│   ├── .env.local.example
│   └── package.json
├── scripts/sample_client.py   # Demo script (full borrow/return flow)
└── docker-compose.yml
```
