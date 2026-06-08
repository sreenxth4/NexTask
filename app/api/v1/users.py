"""
User API endpoints.
GET    /api/v1/users/me              — Get current user's profile
GET    /api/v1/admin/users           — List all users (admin only)
PATCH  /api/v1/admin/users/{id}/role — Change user role (admin only)
PATCH  /api/v1/admin/users/{id}/status — Activate/deactivate user (admin only)
DELETE /api/v1/admin/users/{id}      — Delete a user (admin only)
"""

from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from app.db.session import get_db
from app.core.dependencies import get_current_user, require_admin
from app.models.user import User, UserRole
from app.schemas.user import UserOut, UserListResponse

router = APIRouter(tags=["Users"])


# ──────────────────────────────────────────────
# Schemas for admin operations
# ──────────────────────────────────────────────

class RoleUpdateRequest(BaseModel):
    """Schema for changing a user's role."""
    role: str = Field(..., description="New role: 'user' or 'admin'")


class StatusUpdateRequest(BaseModel):
    """Schema for activating/deactivating a user."""
    is_active: bool = Field(..., description="True to activate, False to deactivate")


# ──────────────────────────────────────────────
# Authenticated user routes
# ──────────────────────────────────────────────

@router.get(
    "/users/me",
    response_model=UserOut,
    summary="Get current user profile",
    description="Returns the authenticated user's profile information.",
)
def get_my_profile(current_user: User = Depends(get_current_user)):
    return current_user


# ──────────────────────────────────────────────
# Admin-only routes (require_admin dependency)
# ──────────────────────────────────────────────

@router.get(
    "/admin/users",
    response_model=UserListResponse,
    summary="List all users (Admin only)",
    description="Admin endpoint to list all registered users with pagination.",
)
def list_all_users(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(20, ge=1, le=100, description="Max records to return"),
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_admin),
):
    users = db.query(User).offset(skip).limit(limit).all()
    total = db.query(User).count()
    return {"users": users, "total": total}


@router.patch(
    "/admin/users/{user_id}/role",
    response_model=UserOut,
    summary="Change user role (Admin only)",
    description="Promote a user to admin or demote an admin to user. Admins cannot demote themselves.",
)
def change_user_role(
    user_id: str,
    request: RoleUpdateRequest,
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_admin),
):
    # Validate role value
    if request.role not in [UserRole.USER.value, UserRole.ADMIN.value]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid role. Must be '{UserRole.USER.value}' or '{UserRole.ADMIN.value}'",
        )

    # Find target user
    target_user = db.query(User).filter(User.id == user_id).first()
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    # Prevent self-demotion
    if target_user.id == admin_user.id and request.role != UserRole.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot demote yourself. Another admin must do this.",
        )

    target_user.role = request.role
    db.commit()
    db.refresh(target_user)
    return target_user


@router.patch(
    "/admin/users/{user_id}/status",
    response_model=UserOut,
    summary="Activate/deactivate user (Admin only)",
    description="Enable or disable a user account. Deactivated users cannot log in.",
)
def change_user_status(
    user_id: str,
    request: StatusUpdateRequest,
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_admin),
):
    target_user = db.query(User).filter(User.id == user_id).first()
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    # Prevent self-deactivation
    if target_user.id == admin_user.id and not request.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot deactivate your own account",
        )

    target_user.is_active = request.is_active
    db.commit()
    db.refresh(target_user)
    return target_user


@router.delete(
    "/admin/users/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a user (Admin only)",
    description="Permanently delete a user and all their tasks. Cannot delete yourself.",
)
def delete_user(
    user_id: str,
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_admin),
):
    target_user = db.query(User).filter(User.id == user_id).first()
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if target_user.id == admin_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account",
        )

    db.delete(target_user)
    db.commit()
