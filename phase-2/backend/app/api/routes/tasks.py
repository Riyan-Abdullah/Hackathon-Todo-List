"""Owner-scoped Task CRUD and bulk action routes."""

from fastapi import APIRouter, Depends, status
from sqlmodel import Session

from app.api.deps import get_current_user
from app.core.database import get_session
from app.models.entities import (
    TaskCreate,
    TaskListResponse,
    TaskRead,
    TaskUpdate,
    User,
)
from app.services.task_service import (
    clear_completed_for_user,
    create_task_for_user,
    delete_task_for_user,
    list_tasks_for_user,
    mark_all_complete_for_user,
    set_task_completion,
    update_task_for_user,
)

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


@router.get("", response_model=TaskListResponse)
def list_tasks(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> TaskListResponse:
    """List all tasks belonging to the authenticated user."""
    assert current_user.id is not None
    return list_tasks_for_user(session, current_user.id)


@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> TaskRead:
    """Create a new task owned by the authenticated user."""
    assert current_user.id is not None
    return create_task_for_user(session, current_user.id, payload)


@router.post("/mark-all-complete")
def mark_all_complete(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> dict[str, int]:
    """Mark all pending tasks owned by the user as completed."""
    assert current_user.id is not None
    updated = mark_all_complete_for_user(session, current_user.id)
    return {"updated": updated}


@router.post("/clear-completed")
def clear_completed(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> dict[str, int]:
    """Delete all completed tasks owned by the user."""
    assert current_user.id is not None
    cleared = clear_completed_for_user(session, current_user.id)
    return {"cleared": cleared}


@router.put("/{task_id}", response_model=TaskRead)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> TaskRead:
    """Update an owned task's fields."""
    assert current_user.id is not None
    return update_task_for_user(session, current_user.id, task_id, payload)


@router.patch("/{task_id}/complete", response_model=TaskRead)
def complete_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> TaskRead:
    """Mark an owned task as completed."""
    assert current_user.id is not None
    return set_task_completion(session, current_user.id, task_id, completed=True)


@router.patch("/{task_id}/incomplete", response_model=TaskRead)
def incomplete_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> TaskRead:
    """Mark an owned task as incomplete."""
    assert current_user.id is not None
    return set_task_completion(session, current_user.id, task_id, completed=False)


@router.delete("/{task_id}")
def delete_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> dict[str, object]:
    """Delete an owned task."""
    assert current_user.id is not None
    delete_task_for_user(session, current_user.id, task_id)
    return {"deleted": True, "id": task_id}
