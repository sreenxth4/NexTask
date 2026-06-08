"""
NexTask API — Main application entry point.

A scalable task management REST API with role-based authentication.
Built with FastAPI, SQLAlchemy, and PostgreSQL.
"""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError

from app.core.config import get_settings
from app.db.base import Base
from app.db.session import engine
from app.api.v1 import auth, tasks, users, health

# Import models so they register with Base.metadata
from app.models import user, task  # noqa: F401

settings = get_settings()

# Create FastAPI app with metadata for Swagger docs
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "NexTask is a scalable task management REST API with role-based authentication. "
        "It supports user registration, JWT-based auth, and full CRUD operations on tasks."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/api/v1/openapi.json",
)

# ──────────────────────────────────────────────
# CORS Middleware — allow frontend to connect
# ──────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ──────────────────────────────────────────────
# Global Exception Handlers
# ──────────────────────────────────────────────


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle Pydantic validation errors with consistent JSON format."""
    errors = []
    for error in exc.errors():
        errors.append({
            "field": " → ".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"],
        })
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "Validation Error",
            "status_code": 422,
            "detail": errors,
        },
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Catch-all handler for unhandled exceptions."""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal Server Error",
            "status_code": 500,
            "detail": "An unexpected error occurred. Please try again later.",
        },
    )


# ──────────────────────────────────────────────
# Create tables on startup (development mode)
# ──────────────────────────────────────────────


@app.on_event("startup")
def on_startup():
    """Create database tables if they don't exist."""
    Base.metadata.create_all(bind=engine)


# ──────────────────────────────────────────────
# Register API routers under /api/v1
# ──────────────────────────────────────────────

app.include_router(auth.router, prefix="/api/v1")
app.include_router(tasks.router, prefix="/api/v1")
app.include_router(users.router, prefix="/api/v1")
app.include_router(health.router, prefix="/api/v1")


# ──────────────────────────────────────────────
# Root endpoint
# ──────────────────────────────────────────────


@app.get("/", tags=["Root"])
def root():
    """Root endpoint with API information."""
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/api/v1/health",
    }
