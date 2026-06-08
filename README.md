# NexTask — Scalable Task Management API

![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=flat-square&logo=fastapi)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python)
![React](https://img.shields.io/badge/React-18-61DAFB?style=flat-square&logo=react)
![JWT](https://img.shields.io/badge/Auth-JWT-000000?style=flat-square)

NexTask is a **scalable REST API** for task management with **role-based authentication**, built using **FastAPI** + **SQLAlchemy** + **SQLite/PostgreSQL**, with a **React (Vite)** frontend.

### Dashboard Preview

![NexTask Dashboard — Task Management UI](docs/dashboard_preview.png)

---

## 🏗 Tech Stack

| Layer       | Technology                                    |
|-------------|-----------------------------------------------|
| **Backend** | FastAPI, SQLAlchemy, Pydantic, python-jose     |
| **Database**| SQLite (dev) / PostgreSQL (prod)               |
| **Auth**    | JWT (access + refresh tokens), bcrypt hashing  |
| **Frontend**| React 18, Vite, Axios, React Router           |
| **Docs**    | Swagger UI (auto-generated), Postman Collection|

> **Database Note:** SQLite is used for local development — zero setup, no external DB required.
> To switch to PostgreSQL for production, simply update `DATABASE_URL` in `.env`:
> ```
> # SQLite (default — local dev)
> DATABASE_URL=sqlite:///./nextask.db
>
> # PostgreSQL (production)
> DATABASE_URL=postgresql://user:password@localhost:5432/nextask
> ```
> The codebase handles both automatically via `app/db/session.py` (SQLite pragmas, connection args).

---

## 📁 Project Structure

```
app/
├── api/v1/
│   ├── auth.py          # Register, login, refresh endpoints
│   ├── tasks.py         # Task CRUD endpoints
│   ├── users.py         # User profile, admin user list
│   └── health.py        # Health check endpoint
├── core/
│   ├── config.py        # Env vars via pydantic-settings
│   ├── security.py      # JWT creation/verification, password hashing
│   └── dependencies.py  # get_current_user, require_admin guards
├── models/
│   ├── user.py          # User ORM model
│   └── task.py          # Task ORM model
├── schemas/
│   ├── auth.py          # Auth request/response schemas
│   ├── user.py          # User output schemas
│   └── task.py          # Task CRUD schemas
├── services/
│   ├── auth_service.py  # Auth business logic
│   └── task_service.py  # Task CRUD business logic
├── db/
│   ├── base.py          # SQLAlchemy declarative base
│   └── session.py       # Engine & session factory
└── main.py              # FastAPI app entry point
frontend/
├── src/
│   ├── api/axios.js     # Axios instance with JWT interceptor
│   ├── components/      # ProtectedRoute
│   ├── pages/           # Register, Login, Dashboard, AdminPanel
│   ├── App.jsx          # Main app with routing
│   └── index.css        # Global styles
└── package.json
```

---

## 🚀 Setup & Run

### Prerequisites
- Python 3.11+
- Node.js 18+

### Backend Setup

```bash
# Clone the repo
git clone https://github.com/yourusername/nextask.git
cd nextask

# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Configure environment
# Edit .env file with your settings (defaults work for development)

# Run the API server
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`
Swagger docs at `http://localhost:8000/docs`

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`

### Create Admin User

```bash
# Run the seed script to create the default admin
python -m app.seed_admin
```

### Test Credentials

| Role  | Email                | Password       |
|-------|----------------------|----------------|
| Admin | `admin@nextask.com`  | `admin123456`  |
| User  | `test@example.com`   | `testpass123`  |

> **Note:** These are seeded test accounts for evaluation only.
> In production, admin accounts are created via a secure internal process,
> never exposed publicly.

---

## 🔌 API Endpoints

### Authentication
| Method | Endpoint                | Description              | Auth Required |
|--------|-------------------------|--------------------------|:-------------:|
| POST   | `/api/v1/auth/register` | Register a new user      | No            |
| POST   | `/api/v1/auth/login`    | Login & get JWT tokens   | No            |
| POST   | `/api/v1/auth/refresh`  | Refresh access token     | No            |

### Tasks
| Method | Endpoint                | Description              | Auth Required |
|--------|-------------------------|--------------------------|:-------------:|
| POST   | `/api/v1/tasks`         | Create a task            | Yes           |
| GET    | `/api/v1/tasks`         | List tasks (paginated)   | Yes           |
| GET    | `/api/v1/tasks/{id}`    | Get a task by ID         | Yes           |
| PATCH  | `/api/v1/tasks/{id}`    | Update a task            | Yes           |
| DELETE | `/api/v1/tasks/{id}`    | Delete a task            | Yes           |

### Users & Admin
| Method | Endpoint                          | Description                  | Auth Required |
|--------|-----------------------------------|------------------------------|:-------------:|
| GET    | `/api/v1/users/me`                | Get own profile              | Yes           |
| GET    | `/api/v1/admin/users`             | List all users               | Admin only    |
| PATCH  | `/api/v1/admin/users/{id}/role`   | Change user role (user/admin)| Admin only    |
| PATCH  | `/api/v1/admin/users/{id}/status` | Activate/deactivate user     | Admin only    |
| DELETE | `/api/v1/admin/users/{id}`        | Delete user & their tasks    | Admin only    |

### Health
| Method | Endpoint                | Description              | Auth Required |
|--------|-------------------------|--------------------------|:-------------:|
| GET    | `/api/v1/health`        | Health check (DB status) | No            |

### Query Parameters for GET /api/v1/tasks
- `page` (int, default 1): Page number
- `limit` (int, default 10, max 100): Items per page
- `status` (enum): Filter by `todo`, `in_progress`, `done`
- `priority` (enum): Filter by `low`, `medium`, `high`

---

## 🗄 Database Schema

### users
| Column          | Type         | Notes                    |
|-----------------|-------------|--------------------------|
| id              | UUID (str)  | Primary key, auto-gen    |
| email           | VARCHAR(255)| Unique, indexed          |
| hashed_password | VARCHAR(255)| bcrypt hashed            |
| role            | VARCHAR(10) | 'user' or 'admin'        |
| is_active       | BOOLEAN     | Default true             |
| created_at      | VARCHAR(50) | ISO 8601 timestamp       |

### tasks
| Column      | Type         | Notes                         |
|-------------|-------------|-------------------------------|
| id          | UUID (str)  | Primary key, auto-gen         |
| title       | VARCHAR(255)| Required                      |
| description | TEXT        | Optional                      |
| status      | VARCHAR(20) | todo / in_progress / done     |
| priority    | VARCHAR(10) | low / medium / high           |
| due_date    | VARCHAR(10) | YYYY-MM-DD format, optional   |
| owner_id    | UUID (str)  | FK → users.id (CASCADE)       |
| created_at  | VARCHAR(50) | ISO 8601 timestamp            |
| updated_at  | VARCHAR(50) | Auto-updated on modification  |

---

## 🔒 Security Practices

- **Password Hashing**: bcrypt (direct) — industry-standard, salted hashing
- **JWT Tokens**: 15-minute access tokens + 7-day refresh tokens
- **Role-Based Access**: Route-level guards via FastAPI dependencies
- **Input Validation**: Pydantic schemas on all endpoints (prevents injection)
- **No Sensitive Data in JWT**: Only user ID and role in token payload
- **CORS**: Configurable allowed origins
- **Ownership Enforcement**: Users can only access their own tasks

---

## 📖 API Documentation

- **Swagger UI**: `http://localhost:8000/docs` (interactive)
- **ReDoc**: `http://localhost:8000/redoc` (read-only)
- **Postman Collection**: See `docs/NexTask.postman_collection.json`

### Swagger UI Preview

![Swagger Overview — Auth Endpoints](docs/swagger_overview.png)

![Swagger Endpoints — Tasks, Users & Admin](docs/swagger_endpoints.png)

---

## 🐳 Docker Deployment

```bash
docker-compose up --build
```

See [docker-compose.yml](docker-compose.yml) for configuration.

---

## 📈 Scalability

See [SCALABILITY.md](SCALABILITY.md) for detailed scalability notes covering microservices, caching, horizontal scaling, async DB, and background jobs.

---

## License

MIT
