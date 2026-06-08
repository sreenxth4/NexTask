"""
Pydantic schemas for task requests and responses.
"""

from typing import Optional
from pydantic import BaseModel, Field

from app.models.task import TaskStatus, TaskPriority


class TaskCreate(BaseModel):
    """Schema for creating a new task."""
    title: str = Field(
        ..., min_length=1, max_length=255, description="Task title"
    )
    description: Optional[str] = Field(
        None, max_length=2000, description="Task description"
    )
    status: TaskStatus = Field(
        default=TaskStatus.TODO, description="Task status"
    )
    priority: TaskPriority = Field(
        default=TaskPriority.MEDIUM, description="Task priority"
    )
    due_date: Optional[str] = Field(
        None, description="Task due date (YYYY-MM-DD)"
    )


class TaskUpdate(BaseModel):
    """Schema for partially updating a task."""
    title: Optional[str] = Field(
        None, min_length=1, max_length=255, description="Task title"
    )
    description: Optional[str] = Field(
        None, max_length=2000, description="Task description"
    )
    status: Optional[TaskStatus] = Field(
        None, description="Task status"
    )
    priority: Optional[TaskPriority] = Field(
        None, description="Task priority"
    )
    due_date: Optional[str] = Field(
        None, description="Task due date"
    )


class TaskOut(BaseModel):
    """Schema for task data in API responses."""
    id: str = Field(..., description="Task UUID")
    title: str = Field(..., description="Task title")
    description: Optional[str] = Field(None, description="Task description")
    status: str = Field(..., description="Task status")
    priority: str = Field(..., description="Task priority")
    due_date: Optional[str] = Field(None, description="Task due date")
    owner_id: str = Field(..., description="Owner user UUID")
    created_at: str = Field(..., description="Creation timestamp")
    updated_at: str = Field(..., description="Last update timestamp")

    model_config = {"from_attributes": True}


class TaskListResponse(BaseModel):
    """Schema for paginated task list response."""
    tasks: list[TaskOut] = Field(..., description="List of tasks")
    total: int = Field(..., description="Total number of tasks")
    page: int = Field(..., description="Current page number")
    limit: int = Field(..., description="Items per page")
