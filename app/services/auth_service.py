"""
Authentication service — business logic for register and login.
"""

from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.user import User, UserRole
from app.core.security import hash_password, verify_password, create_access_token, create_refresh_token


def register_user(db: Session, email: str, password: str) -> User:
    """
    Register a new user.

    Args:
        db: Database session.
        email: User email address.
        password: Plain text password.

    Returns:
        The newly created User object.

    Raises:
        HTTPException 409: If email is already registered.
    """
    # Check if email already exists
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )

    # Create new user with hashed password
    user = User(
        email=email,
        hashed_password=hash_password(password),
        role=UserRole.USER.value,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str) -> dict:
    """
    Authenticate a user and return JWT tokens.

    Args:
        db: Database session.
        email: User email address.
        password: Plain text password.

    Returns:
        Dictionary with access_token, refresh_token, and token_type.

    Raises:
        HTTPException 401: If credentials are invalid.
    """
    user = db.query(User).filter(User.email == email).first()

    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is deactivated",
        )

    # Generate tokens
    access_token = create_access_token(
        subject=str(user.id),
        role=user.role,
    )
    refresh_token = create_refresh_token(subject=str(user.id))

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }
