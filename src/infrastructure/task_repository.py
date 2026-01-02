"""
Infrastructure layer: TaskRepository

This module provides in-memory storage for Task entities using a dictionary.
"""

from domain.task import Task


class TaskRepository:
    """
    In-memory repository for Task entities.

    Uses a dictionary keyed by task ID for O(1) lookup, insertion, and deletion.
    All data is lost when the application exits (no persistence in Phase I).
    """

    def __init__(self) -> None:
        """Initialize empty task storage."""
        self._tasks: dict[int, Task] = {}

    def save(self, task: Task) -> None:
        """
        Store or update a task in memory.

        Args:
            task: Task entity to save
        """
        self._tasks[task.id] = task

    def find_by_id(self, task_id: int) -> Task | None:
        """
        Retrieve a task by its ID.

        Args:
            task_id: Unique task identifier

        Returns:
            Task if found, None otherwise
        """
        return self._tasks.get(task_id)

    def find_all(self) -> list[Task]:
        """
        Retrieve all tasks.

        Returns:
            List of all tasks (unsorted)
        """
        return list(self._tasks.values())

    def delete(self, task_id: int) -> bool:
        """
        Remove a task from storage.

        Args:
            task_id: Unique task identifier

        Returns:
            True if task was deleted, False if task didn't exist
        """
        if task_id in self._tasks:
            del self._tasks[task_id]
            return True
        return False

    def count(self) -> int:
        """
        Get the total number of tasks.

        Returns:
            Number of tasks in storage
        """
        return len(self._tasks)
