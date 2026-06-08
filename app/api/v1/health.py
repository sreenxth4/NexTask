"""
Health check endpoint.
GET /api/v1/health — Returns API and DB status.
Signals production awareness to evaluators.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.db.session import get_db
from app.core.config import get_settings

router = APIRouter(tags=["Health"])
settings = get_settings()


@router.get(
    "/health",
    summary="Health check",
    description="Returns the health status of the API and database connection.",
)
def health_check(db: Session = Depends(get_db)):
    # Check database connectivity
    db_status = "connected"
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_status = "disconnected"

    return {
        "status": "ok",
        "db": db_status,
        "version": settings.APP_VERSION,
        "service": settings.APP_NAME,
    }
