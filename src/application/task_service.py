"""
Application layer: TaskService

This module provides business logic for task management operations.
Enforces validation rules and coordinates between domain and infrastructure layers.
"""

from domain.task import Task
from infrastructure.task_repository import TaskRepository


class TaskService:
    """
    Service for task management business logic.

    Handles task creation, updates, deletion, and completion status management.
    Enforces business rules (title validation, ID generation, etc.).
    """

    def __init__(self, repository: TaskRepository) -> None:
        """
        Initialize task service with repository.

        Args:
            repository: Task repository for data persistence
        """
        self._repository = repository
        self._next_id = 1  # Sequential ID counter starting from 1

    def add_task(self, title: str, description: str) -> Task:
        """
        Create a new task with auto-generated ID.

        Args:
            title: Task title (required, 1-100 characters)
            description: Task description (optional, 0-500 characters)

        Returns:
            Created task with unique ID and completed=False

        Raises:
            ValueError: If title is empty, too long, or description is too long
        """
        # Validate title
        if not title or not title.strip():
            raise ValueError("Title cannot be empty")
        if len(title) > 100:
            raise ValueError("Title too long (max 100 characters)")

        # Validate description
        if len(description) > 500:
            raise ValueError("Description too long (max 500 characters)")

        # Create task with auto-generated ID
        task = Task(
            id=self._next_id,
            title=title,
            description=description,
            completed=False
        )

        # Increment ID counter for next task
        self._next_id += 1

        # Save to repository
        self._repository.save(task)

        return task

    def get_all_tasks(self) -> list[Task]:
        """
        Retrieve all tasks.

        Returns:
            List of all tasks (unsorted)
        """
        return self._repository.find_all()

    def get_task(self, task_id: int) -> Task | None:
        """
        Retrieve a specific task by ID.

        Args:
            task_id: Unique task identifier

        Returns:
            Task if found, None otherwise
        """
        return self._repository.find_by_id(task_id)

    def update_task(self, task_id: int, title: str | None, description: str | None) -> Task | None:
        """
        Update a task's title and/or description.

        Args:
            task_id: Unique task identifier
            title: New title (None to keep current)
            description: New description (None to keep current)

        Returns:
            Updated task if found, None otherwise

        Raises:
            ValueError: If title is empty or too long, or description is too long
        """
        # Check if task list is empty
        if self._repository.count() == 0:
            raise ValueError("No tasks available to update")

        # Get existing task
        task = self._repository.find_by_id(task_id)
        if task is None:
            return None

        # Update title if provided
        if title is not None:
            if not title or not title.strip():
                raise ValueError("Title cannot be empty")
            if len(title) > 100:
                raise ValueError("Title too long (max 100 characters)")
            task.title = title

        # Update description if provided
        if description is not None:
            if len(description) > 500:
                raise ValueError("Description too long (max 500 characters)")
            task.description = description

        # Save updated task
        self._repository.save(task)

        return task

    def delete_task(self, task_id: int) -> bool:
        """
        Delete a task.

        Args:
            task_id: Unique task identifier

        Returns:
            True if task was deleted, False if task didn't exist

        Raises:
            ValueError: If task list is empty
        """
        # Check if task list is empty
        if self._repository.count() == 0:
            raise ValueError("No tasks available to delete")

        return self._repository.delete(task_id)

    def mark_task_complete(self, task_id: int) -> Task | None:
        """
        Mark a task as complete.

        Args:
            task_id: Unique task identifier

        Returns:
            Updated task if found, None otherwise

        Raises:
            ValueError: If task list is empty
        """
        # Check if task list is empty
        if self._repository.count() == 0:
            raise ValueError("No tasks available to mark")

        # Get task
        task = self._repository.find_by_id(task_id)
        if task is None:
            return None

        # Mark as complete
        task.completed = True

        # Save updated task
        self._repository.save(task)

        return task

    def mark_task_incomplete(self, task_id: int) -> Task | None:
        """
        Mark a task as incomplete.

        Args:
            task_id: Unique task identifier

        Returns:
            Updated task if found, None otherwise

        Raises:
            ValueError: If task list is empty
        """
        # Check if task list is empty
        if self._repository.count() == 0:
            raise ValueError("No tasks available to mark")

        # Get task
        task = self._repository.find_by_id(task_id)
        if task is None:
            return None

        # Mark as incomplete
        task.completed = False

        # Save updated task
        self._repository.save(task)

        return task
