"""
Task CRUD API endpoints.
POST   /api/v1/tasks       — Create a task
GET    /api/v1/tasks       — List tasks (with pagination & filters)
GET    /api/v1/tasks/{id}  — Get a single task
PATCH  /api/v1/tasks/{id}  — Update a task
DELETE /api/v1/tasks/{id}  — Delete a task
"""

from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.task import TaskStatus, TaskPriority
from app.schemas.task import TaskCreate, TaskUpdate, TaskOut, TaskListResponse
from app.services.task_service import (
    create_task,
    get_tasks,
    get_task_by_id,
    update_task,
    delete_task,
)

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.post(
    "",
    response_model=TaskOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
    description="Create a new task. The owner is automatically set to the authenticated user.",
)
def create_new_task(
    task_data: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return create_task(db, task_data, owner_id=current_user.id)


@router.get(
    "",
    response_model=TaskListResponse,
    summary="List tasks",
    description="Get paginated list of tasks. Users see their own tasks. Admins see all tasks. Supports status and priority filters.",
)
def list_tasks(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    status: Optional[TaskStatus] = Query(None, description="Filter by status"),
    priority: Optional[TaskPriority] = Query(None, description="Filter by priority"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_tasks(
        db,
        current_user=current_user,
        page=page,
        limit=limit,
        status_filter=status,
        priority_filter=priority,
    )


@router.get(
    "/{task_id}",
    response_model=TaskOut,
    summary="Get a task by ID",
    description="Retrieve a single task. Users can only access their own tasks. Admins can access any task.",
)
def get_single_task(
    task_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_task_by_id(db, task_id, current_user)


@router.patch(
    "/{task_id}",
    response_model=TaskOut,
    summary="Update a task",
    description="Partially update a task. Only the owner or admin can update.",
)
def update_existing_task(
    task_id: str,
    task_data: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return update_task(db, task_id, task_data, current_user)


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a task",
    description="Delete a task. Only the owner or admin can delete.",
)
def delete_existing_task(
    task_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    delete_task(db, task_id, current_user)
