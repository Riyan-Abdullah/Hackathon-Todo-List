# Data Model: Phase I Console Todo Application

**Date**: 2026-01-02
**Feature**: 001-phase-1-console-todo
**Phase**: Design (Phase 1)

## Overview

Phase I data model consists of a single entity (Task) stored in-memory using a dictionary structure. The model supports basic CRUD operations with no persistence beyond runtime.

## Entity: Task

### Description

Represents a single todo item with a unique identifier, title, description, and completion status. Tasks are the core domain object for Phase I, supporting all 5 user stories (View, Add, Update, Delete, Mark Complete/Incomplete).

### Attributes

| Attribute | Type | Required | Constraints | Default | Description |
|-----------|------|----------|-------------|---------|-------------|
| `id` | `int` | Yes (auto) | ≥1, unique | Auto-generated | Unique positive integer identifier, assigned sequentially starting from 1 |
| `title` | `str` | Yes (user) | 1-100 chars, non-empty | None | Short description of the task, required at creation and update |
| `description` | `str` | No | 0-500 chars | Empty string `""` | Optional detailed information about the task |
| `completed` | `bool` | Yes (auto) | True or False | `False` | Indicates whether the task has been marked as complete |

### Implementation (Python Dataclass)

```python
from dataclasses import dataclass

@dataclass
class Task:
    """
    Domain entity representing a todo item.

    Attributes:
        id: Unique positive integer identifier (auto-generated)
        title: Required task description (1-100 characters)
        description: Optional task details (0-500 characters)
        completed: Completion status (defaults to False)
    """
    id: int
    title: str
    description: str
    completed: bool = False
```

### Validation Rules

**Enforced in Application Layer** (TaskService):

1. **ID Validation**:
   - Must be positive integer (≥1)
   - System-generated (user cannot specify)
   - Unique within session (no ID reuse after deletion)
   - Sequential (1, 2, 3, ...)

2. **Title Validation**:
   - Must not be empty or whitespace-only
   - Maximum length: 100 characters
   - Required at creation and update
   - No special character restrictions (any Unicode allowed)

3. **Description Validation**:
   - Can be empty string
   - Maximum length: 500 characters
   - Optional (user can skip during input)
   - No special character restrictions (any Unicode allowed)

4. **Completed Validation**:
   - Must be boolean (True or False)
   - Cannot be set directly by user (only via "Mark Complete/Incomplete" operations)
   - Defaults to False at creation

### State Transitions

```
[New Task]
    ↓
[Created] (id=auto, title=user, description=user, completed=False)
    ↓
    ├─→ [Updated] (title/description modified, completed unchanged)
    ├─→ [Marked Complete] (completed: False → True)
    ├─→ [Marked Incomplete] (completed: True → False)
    └─→ [Deleted] (removed from storage)
```

**Allowed Transitions**:
1. **Create**: `null → Task(id, title, description, completed=False)`
2. **Update**: `Task → Task'` (title and/or description changed, id/completed unchanged)
3. **Mark Complete**: `Task(completed=False) → Task(completed=True)`
4. **Mark Incomplete**: `Task(completed=True) → Task(completed=False)`
5. **Delete**: `Task → null` (removed from storage)

**Invariants**:
- ID never changes after creation
- ID is always positive integer ≥1
- Title is never empty after validation
- Completed is always boolean (never null/undefined)
- Tasks are never partially updated (operations are atomic)

## Storage Model

### In-Memory Dictionary

**Structure**: `dict[int, Task]` (task ID as key, Task object as value)

**Rationale**:
- O(1) lookup, insertion, update, deletion by ID
- Simple implementation (native Python type)
- No persistence needed (data lost on application exit - expected behavior)

**Example**:
```python
{
    1: Task(id=1, title="Buy groceries", description="Milk, eggs, bread", completed=False),
    2: Task(id=2, title="Call dentist", description="Schedule annual checkup", completed=True),
    3: Task(id=3, title="Finish report", description="Q4 summary", completed=False)
}
```

### ID Counter

**Structure**: `int` (single integer tracking next available ID)

**Behavior**:
- Starts at 1 when application launches
- Increments after each task creation
- Never decrements (IDs not reused after deletion)
- Resets to 1 on application restart

**Example Flow**:
```
Application starts: _next_id = 1
User adds task "Buy groceries": Task(id=1), _next_id = 2
User adds task "Call dentist": Task(id=2), _next_id = 3
User deletes task 1: _next_id = 3 (unchanged)
User adds task "Finish report": Task(id=3), _next_id = 4
```

## Relationships

Phase I has no relationships between entities (single entity model).

**Future Phases** (out of scope for Phase I):
- Phase II: Task → User (one-to-many, each task belongs to one user)
- Phase III: Task → Agent (one-to-many, agent can manage tasks)
- Phase IV: Task → Category, Task → Tag (many-to-many, advanced organization)

## Data Access Patterns

### TaskRepository Interface

```python
class TaskRepository:
    """
    Infrastructure layer component for in-memory task storage.
    """

    def save(self, task: Task) -> None:
        """Store or update a task in memory."""
        pass

    def find_by_id(self, task_id: int) -> Task | None:
        """Retrieve task by ID, return None if not found."""
        pass

    def find_all(self) -> list[Task]:
        """Retrieve all tasks (unsorted)."""
        pass

    def delete(self, task_id: int) -> bool:
        """Remove task by ID, return True if deleted, False if not found."""
        pass

    def count(self) -> int:
        """Return total number of tasks."""
        pass
```

### Operation Complexity

| Operation | Complexity | Notes |
|-----------|------------|-------|
| `save(task)` | O(1) | Dictionary insertion/update |
| `find_by_id(id)` | O(1) | Dictionary lookup |
| `find_all()` | O(n) | Iterate all dictionary values, n = number of tasks |
| `delete(id)` | O(1) | Dictionary deletion |
| `count()` | O(1) | Dictionary length |

**Performance at Scale**:
- 100 tasks: All operations <1ms
- 1000 tasks: All operations <10ms (exceeds Phase I spec of 100 tasks)

## Validation Examples

### Valid Tasks

```python
# Minimal valid task
Task(id=1, title="Do something", description="", completed=False)

# Complete valid task
Task(id=2, title="Buy groceries", description="Milk, eggs, bread, coffee", completed=True)

# Task with maximum length title
Task(id=3, title="A" * 100, description="", completed=False)

# Task with maximum length description
Task(id=4, title="Long task", description="B" * 500, completed=False)
```

### Invalid Tasks (Caught by Validation)

```python
# Empty title
Task(id=1, title="", description="", completed=False)
# Raises: ValueError("Title cannot be empty")

# Title too long
Task(id=2, title="A" * 101, description="", completed=False)
# Raises: ValueError("Title too long (max 100 characters)")

# Description too long
Task(id=3, title="Valid", description="B" * 501, completed=False)
# Raises: ValueError("Description too long (max 500 characters)")

# Negative ID
Task(id=-1, title="Valid", description="", completed=False)
# Raises: ValueError("Invalid task ID") (if validated)

# Zero ID
Task(id=0, title="Valid", description="", completed=False)
# Raises: ValueError("Invalid task ID") (if validated)
```

## Migration Path to Phase II+

**Phase I** (Current):
- In-memory dictionary storage
- No persistence
- Single user (no auth)

**Phase II** (Future):
- Add database persistence (SQLModel + Neon DB per constitution)
- Add User entity and Task → User relationship
- Add authentication
- Domain layer (Task entity) remains unchanged
- Application layer (TaskService) remains mostly unchanged
- Infrastructure layer (TaskRepository) replaced with database implementation

**Design Consideration**: Clean architecture ensures Task entity and TaskService logic survive infrastructure changes in future phases. Phase II will swap in-memory repository for database repository without modifying domain or application layers.

## Summary

Phase I data model consists of:
- **1 Entity**: Task (id, title, description, completed)
- **Storage**: In-memory dictionary (no persistence)
- **ID Generation**: Sequential counter starting from 1
- **Validation**: Application layer enforces business rules
- **Complexity**: O(1) for most operations, O(n) for view all
- **Scale**: Handles 100+ tasks (meets Phase I requirements)

All design decisions comply with:
- Constitutional principles (clean architecture, Python standard library)
- Phase I constraints (no persistence, single entity, in-memory only)
- Spec requirements (FR-001 through FR-012, all 5 user stories)

Ready for contracts definition and quickstart guide.
