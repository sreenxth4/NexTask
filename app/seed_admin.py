"""
Seed script — Create the first admin user.

Usage:
    python -m app.seed_admin

This creates an admin user with the credentials below.
Change the email/password before running in production.
"""

from app.db.session import SessionLocal
from app.db.base import Base
from app.db.session import engine
from app.models.user import User, UserRole
from app.models.task import Task  # noqa: F401
from app.core.security import hash_password

# ──────────────────────────────────────────────
# Admin credentials — CHANGE THESE IN PRODUCTION
# ──────────────────────────────────────────────
ADMIN_EMAIL = "admin@nextask.com"
ADMIN_PASSWORD = "admin123456"


def seed_admin():
    """Create the admin user if it doesn't exist."""
    # Ensure tables exist
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # Check if admin already exists
        existing = db.query(User).filter(User.email == ADMIN_EMAIL).first()
        if existing:
            if existing.role != UserRole.ADMIN.value:
                existing.role = UserRole.ADMIN.value
                db.commit()
                print(f"[OK] User '{ADMIN_EMAIL}' promoted to admin.")
            else:
                print(f"[INFO] Admin user '{ADMIN_EMAIL}' already exists.")
            return

        # Create admin user
        admin = User(
            email=ADMIN_EMAIL,
            hashed_password=hash_password(ADMIN_PASSWORD),
            role=UserRole.ADMIN.value,
            is_active=True,
        )
        db.add(admin)
        db.commit()
        print(f"[OK] Admin user created successfully!")
        print(f"   Email:    {ADMIN_EMAIL}")
        print(f"   Password: {ADMIN_PASSWORD}")
        print(f"   Role:     admin")
        print(f"\n[WARNING] Change these credentials in production!")

    finally:
        db.close()


if __name__ == "__main__":
    seed_admin()
