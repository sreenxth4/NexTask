"""
Pydantic schemas for user responses.
"""

from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class UserOut(BaseModel):
    """Schema for user data in API responses."""
    id: str = Field(..., description="User UUID")
    email: EmailStr = Field(..., description="User email")
    role: str = Field(..., description="User role (user/admin)")
    is_active: bool = Field(..., description="Whether user is active")
    created_at: str = Field(..., description="Account creation timestamp")

    model_config = {"from_attributes": True}


class UserListResponse(BaseModel):
    """Schema for paginated user list response."""
    users: list[UserOut] = Field(..., description="List of users")
    total: int = Field(..., description="Total number of users")
