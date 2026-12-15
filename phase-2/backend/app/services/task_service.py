"""
Owner-scoped task service backed by SQLModel sessions.
"""

from datetime import date
from fastapi import HTTPException, status
from sqlmodel import Session, select

from app.core.config import get_settings
from app.models.entities import (
    Task,
    TaskCreate,
    TaskListResponse,
    TaskRead,
    TaskStats,
    TaskUpdate,
    utc_now,
)


def _get_owned_task_or_404(session: Session, owner_id: int, task_id: int) -> Task:
    task = session.exec(
        select(Task).where(Task.id == task_id, Task.owner_id == owner_id)
    ).first()
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with ID {task_id} not found.",
        )
    return task


def list_tasks_for_user(session: Session, owner_id: int) -> TaskListResponse:
    """Return all tasks belonging to owner_id along with summary statistics."""
    tasks = list(
        session.exec(
            select(Task).where(Task.owner_id == owner_id).order_by(Task.id.asc())
        ).all()
    )
    today_iso = date.today().isoformat()
    completed_count = sum(1 for task in tasks if task.completed)
    overdue_count = sum(
        1
        for task in tasks
        if not task.completed and task.due_date and task.due_date < today_iso
    )
    return TaskListResponse(
        tasks=[TaskRead.model_validate(task, from_attributes=True) for task in tasks],
        stats=TaskStats(
            total=len(tasks),
            completed=completed_count,
            incomplete=len(tasks) - completed_count,
            overdue=overdue_count,
        ),
        storage=get_settings().storage_backend,
    )


def create_task_for_user(session: Session, owner_id: int, payload: TaskCreate) -> TaskRead:
    """Create a task owned by the authenticated user."""
    task = Task(
        owner_id=owner_id,
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
        due_date=payload.due_date,
        category=payload.category,
        completed=False,
    )
    session.add(task)
    session.commit()
    session.refresh(task)
    return TaskRead.model_validate(task, from_attributes=True)


def update_task_for_user(
    session: Session,
    owner_id: int,
    task_id: int,
    payload: TaskUpdate,
) -> TaskRead:
    """Update fields on an owned task."""
    task = _get_owned_task_or_404(session, owner_id, task_id)

    if payload.title is not None:
        task.title = payload.title
    if payload.description is not None:
        task.description = payload.description
    if payload.priority is not None:
        task.priority = payload.priority
    if payload.due_date is not None:
        task.due_date = payload.due_date
    if payload.category is not None:
        task.category = payload.category

    task.updated_at = utc_now()
    session.add(task)
    session.commit()
    session.refresh(task)
    return TaskRead.model_validate(task, from_attributes=True)


def set_task_completion(
    session: Session,
    owner_id: int,
    task_id: int,
    completed: bool,
) -> TaskRead:
    """Set completion status on an owned task."""
    task = _get_owned_task_or_404(session, owner_id, task_id)
    task.completed = completed
    task.updated_at = utc_now()
    session.add(task)
    session.commit()
    session.refresh(task)
    return TaskRead.model_validate(task, from_attributes=True)


def delete_task_for_user(session: Session, owner_id: int, task_id: int) -> None:
    """Delete an owned task."""
    task = _get_owned_task_or_404(session, owner_id, task_id)
    session.delete(task)
    session.commit()


def mark_all_complete_for_user(session: Session, owner_id: int) -> int:
    """Mark all incomplete tasks owned by owner_id as completed."""
    tasks = list(
        session.exec(
            select(Task).where(Task.owner_id == owner_id, Task.completed == False)  # noqa: E712
        ).all()
    )
    now = utc_now()
    for task in tasks:
        task.completed = True
        task.updated_at = now
        session.add(task)
    session.commit()
    return len(tasks)


def clear_completed_for_user(session: Session, owner_id: int) -> int:
    """Delete all completed tasks owned by owner_id."""
    tasks = list(
        session.exec(
            select(Task).where(Task.owner_id == owner_id, Task.completed == True)  # noqa: E712
        ).all()
    )
    for task in tasks:
        session.delete(task)
    session.commit()
    return len(tasks)
