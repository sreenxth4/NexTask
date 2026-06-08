"""
Task service — business logic for task CRUD operations.
"""

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.task import Task, TaskStatus, TaskPriority
from app.models.user import User, UserRole
from app.schemas.task import TaskCreate, TaskUpdate


def create_task(db: Session, task_data: TaskCreate, owner_id: str) -> Task:
    """Create a new task for the given owner."""
    task = Task(
        title=task_data.title,
        description=task_data.description,
        status=task_data.status.value if isinstance(task_data.status, TaskStatus) else task_data.status,
        priority=task_data.priority.value if isinstance(task_data.priority, TaskPriority) else task_data.priority,
        due_date=task_data.due_date,
        owner_id=owner_id,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def get_tasks(
    db: Session,
    current_user: User,
    page: int = 1,
    limit: int = 10,
    status_filter: Optional[TaskStatus] = None,
    priority_filter: Optional[TaskPriority] = None,
) -> dict:
    """
    Get paginated list of tasks.
    - Regular users see only their own tasks.
    - Admins see all tasks.
    """
    query = db.query(Task)

    # Regular users can only see their own tasks
    if current_user.role != UserRole.ADMIN.value:
        query = query.filter(Task.owner_id == current_user.id)

    # Apply filters
    if status_filter:
        query = query.filter(Task.status == status_filter.value)
    if priority_filter:
        query = query.filter(Task.priority == priority_filter.value)

    # Get total count
    total = query.count()

    # Paginate
    offset = (page - 1) * limit
    tasks = query.order_by(Task.created_at.desc()).offset(offset).limit(limit).all()

    return {
        "tasks": tasks,
        "total": total,
        "page": page,
        "limit": limit,
    }


def get_task_by_id(
    db: Session, task_id: str, current_user: User
) -> Task:
    """
    Get a single task by ID.
    Enforces ownership check (unless admin).
    """
    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    # Ownership check
    if current_user.role != UserRole.ADMIN.value and task.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this task",
        )

    return task


def update_task(
    db: Session, task_id: str, task_data: TaskUpdate, current_user: User
) -> Task:
    """
    Partially update a task.
    Only the owner or admin can update.
    """
    task = get_task_by_id(db, task_id, current_user)

    # Apply partial updates
    update_data = task_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if isinstance(value, (TaskStatus, TaskPriority)):
            value = value.value
        setattr(task, field, value)

    task.updated_at = datetime.now(timezone.utc).isoformat()
    db.commit()
    db.refresh(task)
    return task


def delete_task(
    db: Session, task_id: str, current_user: User
) -> None:
    """
    Delete a task.
    Only the owner or admin can delete.
    """
    task = get_task_by_id(db, task_id, current_user)
    db.delete(task)
    db.commit()
