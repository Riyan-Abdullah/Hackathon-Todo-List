"""
Application layer: TaskService

This module provides business logic for task management operations.
Enforces validation rules and coordinates between domain and infrastructure layers.
"""

from datetime import date

from domain.task import Task
from infrastructure.task_repository import TaskRepository

VALID_PRIORITIES = ("low", "medium", "high")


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
        if hasattr(repository, "get_next_id"):
            self._next_id = repository.get_next_id()
        else:
            self._next_id = 1  # Sequential ID counter starting from 1

    @staticmethod
    def _validate_title(title: str) -> str:
        if not title or not title.strip():
            raise ValueError("Title cannot be empty")
        if len(title) > 100:
            raise ValueError("Title too long (max 100 characters)")
        return title

    @staticmethod
    def _validate_description(description: str) -> str:
        if len(description) > 500:
            raise ValueError("Description too long (max 500 characters)")
        return description

    @staticmethod
    def _validate_priority(priority: str) -> str:
        normalized = priority.strip().lower()
        if normalized not in VALID_PRIORITIES:
            raise ValueError("Priority must be low, medium, or high")
        return normalized

    @staticmethod
    def _validate_due_date(due_date: str) -> str:
        cleaned = due_date.strip()
        if not cleaned:
            return ""
        try:
            date.fromisoformat(cleaned)
        except ValueError as exc:
            raise ValueError("Due date must be a valid YYYY-MM-DD date") from exc
        return cleaned

    @staticmethod
    def _validate_category(category: str) -> str:
        cleaned = category.strip()
        if len(cleaned) > 30:
            raise ValueError("Category too long (max 30 characters)")
        return cleaned

    def _persist_next_id(self) -> None:
        if hasattr(self._repository, "set_next_id"):
            self._repository.set_next_id(self._next_id)

    def add_task(
        self,
        title: str,
        description: str,
        priority: str = "medium",
        due_date: str = "",
        category: str = "",
    ) -> Task:
        """
        Create a new task with auto-generated ID.

        Args:
            title: Task title (required, 1-100 characters)
            description: Task description (optional, 0-500 characters)
            priority: Task priority ("low", "medium", "high")
            due_date: Optional due date (YYYY-MM-DD)
            category: Optional category/tag (0-30 characters)

        Returns:
            Created task with unique ID and completed=False

        Raises:
            ValueError: If validation fails for any field
        """
        validated_title = self._validate_title(title)
        validated_description = self._validate_description(description)
        validated_priority = self._validate_priority(priority)
        validated_due_date = self._validate_due_date(due_date)
        validated_category = self._validate_category(category)

        # Create task with auto-generated ID
        task = Task(
            id=self._next_id,
            title=validated_title,
            description=validated_description,
            completed=False,
            priority=validated_priority,
            due_date=validated_due_date,
            category=validated_category,
        )

        # Increment ID counter for next task and persist if supported
        self._next_id += 1
        self._repository.save(task)
        self._persist_next_id()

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

    def update_task(
        self,
        task_id: int,
        title: str | None,
        description: str | None,
        priority: str | None = None,
        due_date: str | None = None,
        category: str | None = None,
    ) -> Task | None:
        """
        Update a task's fields.

        Args:
            task_id: Unique task identifier
            title: New title (None to keep current)
            description: New description (None to keep current)
            priority: New priority (None to keep current)
            due_date: New due date (None to keep current)
            category: New category (None to keep current)

        Returns:
            Updated task if found, None otherwise

        Raises:
            ValueError: If task list is empty or any field fails validation
        """
        # Check if task list is empty
        if self._repository.count() == 0:
            raise ValueError("No tasks available to update")

        # Get existing task
        task = self._repository.find_by_id(task_id)
        if task is None:
            return None

        if title is not None:
            task.title = self._validate_title(title)

        if description is not None:
            task.description = self._validate_description(description)

        if priority is not None:
            task.priority = self._validate_priority(priority)

        if due_date is not None:
            task.due_date = self._validate_due_date(due_date)

        if category is not None:
            task.category = self._validate_category(category)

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
        if self._repository.count() == 0:
            raise ValueError("No tasks available to mark")

        task = self._repository.find_by_id(task_id)
        if task is None:
            return None

        task.completed = True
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
        if self._repository.count() == 0:
            raise ValueError("No tasks available to mark")

        task = self._repository.find_by_id(task_id)
        if task is None:
            return None

        task.completed = False
        self._repository.save(task)
        return task

    def clear_completed(self) -> int:
        """
        Delete all completed tasks.

        Returns:
            Number of completed tasks removed
        """
        completed_tasks = [t for t in self._repository.find_all() if t.completed]
        for task in completed_tasks:
            self._repository.delete(task.id)
        return len(completed_tasks)

    def mark_all_complete(self) -> int:
        """
        Mark all incomplete tasks as complete.

        Returns:
            Number of tasks updated
        """
        updated_count = 0
        for task in self._repository.find_all():
            if not task.completed:
                task.completed = True
                self._repository.save(task)
                updated_count += 1
        return updated_count
