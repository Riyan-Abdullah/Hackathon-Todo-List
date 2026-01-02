# Phase 0 Research: Phase I Console Todo Application

**Date**: 2026-01-02
**Feature**: 001-phase-1-console-todo
**Phase**: Research (Phase 0)

## Research Questions

This document consolidates research findings for technical decisions made during Phase I planning.

## 1. Task Entity Design

**Question**: What Python structure should be used for the Task entity?

**Decision**: Use Python dataclasses with type annotations

**Rationale**:
- Dataclasses (Python 3.7+) provide automatic generation of `__init__`, `__repr__`, `__eq__`, and `__hash__` methods
- Type annotations enable static type checking with mypy
- Reduces boilerplate code (no manual constructor needed)
- Standard library feature (no external dependencies)
- Supports mutable objects (required for update operation)
- Clean syntax matches domain modeling best practices

**Alternatives Considered**:
1. **Plain Python class with manual `__init__`**
   - Rejected: More boilerplate, manual property definition, error-prone
2. **NamedTuple**
   - Rejected: Immutable (cannot update task title/description after creation)
3. **Pydantic BaseModel**
   - Rejected: External dependency violates Phase I "standard library only" constraint
4. **attrs library**
   - Rejected: External dependency violates Phase I constraint

**Example Implementation**:
```python
from dataclasses import dataclass

@dataclass
class Task:
    id: int
    title: str
    description: str
    completed: bool = False
```

## 2. In-Memory Storage Strategy

**Question**: What data structure should be used to store tasks in memory?

**Decision**: Python dictionary keyed by task ID

**Rationale**:
- O(1) lookup, insertion, update, and deletion by ID
- Native Python type (standard library)
- Simple implementation, no complexity overhead
- Supports iteration for "view all tasks" operation
- Memory efficient for expected scale (100 tasks)
- Easy to reason about and debug

**Alternatives Considered**:
1. **List of Task objects**
   - Rejected: O(n) lookup by ID (linear search), slower for find/update/delete operations
2. **SQLite in-memory database**
   - Rejected: Unnecessary complexity for Phase I, violates "no database" constraint, overkill for simple CRUD
3. **Set of Task objects**
   - Rejected: No indexed access by ID, would require linear search

**Performance Analysis**:
- Dictionary operations: O(1) for get, set, delete; O(n) for iteration (view all)
- Expected scale: 100 tasks
- Memory overhead: ~8KB for 100 tasks (negligible)
- All operations complete in <1ms (user input dominates timing at seconds)

**Example Implementation**:
```python
class TaskRepository:
    def __init__(self):
        self._tasks: dict[int, Task] = {}

    def save(self, task: Task) -> None:
        self._tasks[task.id] = task

    def find_by_id(self, task_id: int) -> Task | None:
        return self._tasks.get(task_id)

    def find_all(self) -> list[Task]:
        return list(self._tasks.values())

    def delete(self, task_id: int) -> bool:
        if task_id in self._tasks:
            del self._tasks[task_id]
            return True
        return False
```

## 3. ID Generation Strategy

**Question**: How should unique task IDs be generated?

**Decision**: Global counter starting from 1, incrementing on each task creation

**Rationale**:
- Spec explicitly requires "sequential integer ID starting from 1" (FR-003)
- Simple implementation: single integer variable, increment after each add
- Guarantees uniqueness within session
- Human-readable IDs (1, 2, 3, ...) match user expectations
- No need for ID reclamation after delete (IDs are not reused)

**Alternatives Considered**:
1. **UUID (universally unique identifier)**
   - Rejected: Spec requires integer IDs, not string UUIDs; overkill for single-user application
2. **max(existing_ids) + 1**
   - Rejected: Requires scanning all tasks on each add (O(n)), more complex, counter approach is simpler
3. **Timestamp-based ID**
   - Rejected: Not sequential integers, could have collisions if two tasks added in same millisecond

**Implementation Note**:
- Counter never decrements (even after task deletion)
- Counter resets to 0 on application restart (expected behavior - in-memory only)

**Example Implementation**:
```python
class TaskService:
    def __init__(self, repository: TaskRepository):
        self._repository = repository
        self._next_id = 1

    def add_task(self, title: str, description: str) -> Task:
        task = Task(
            id=self._next_id,
            title=title,
            description=description,
            completed=False
        )
        self._next_id += 1
        self._repository.save(task)
        return task
```

## 4. CLI Control Flow

**Question**: What pattern should be used for the console menu loop?

**Decision**: `while True` loop with try-except blocks for error handling

**Rationale**:
- Standard pattern for CLI applications with interactive menus
- Loop continues until user explicitly selects "Exit" option (break statement)
- Try-except blocks catch `ValueError` for invalid input types (non-numeric menu choice, non-integer ID)
- Clear separation of menu display, user input, and operation execution
- Easy to extend with new menu options in future phases

**Alternatives Considered**:
1. **Recursive function calls** (menu calls itself after each operation)
   - Rejected: Risk of stack overflow in long-running sessions, poor resource management
2. **Command-line arguments** (e.g., `python main.py add "Buy groceries"`)
   - Rejected: Spec explicitly requires interactive menu (FR-001), not single-command execution

**Control Flow**:
```
1. Display welcome message
2. While True:
   a. Display menu options
   b. Read user input (menu choice)
   c. Try:
      - Parse input as integer
      - Validate input in range 1-7
      - Execute corresponding operation
      - Display confirmation or error message
   d. Except ValueError:
      - Display error message for invalid input
   e. If user selected "Exit" (7), break loop
3. Display goodbye message
4. Exit application
```

## 5. Input Validation Strategy

**Question**: Where should input validation be performed in the architecture?

**Decision**: Multi-layer validation approach
- **Infrastructure layer (CLI)**: Parse input types (string → integer), catch `ValueError`
- **Application layer (TaskService)**: Enforce business rules (title non-empty, ID exists, length constraints)
- **Domain layer (Task)**: No validation (pure data structure)

**Rationale**:
- **Separation of concerns**: Each layer has distinct validation responsibility
- **Infrastructure validates format**: User input parsing (e.g., "abc" cannot be converted to integer)
- **Application validates business rules**: Domain constraints (e.g., title cannot be empty per FR-004)
- **Domain remains pure**: Task entity is simple dataclass with no validation logic
- **Clean architecture compliance**: Dependencies flow inward (Infrastructure → Application → Domain)

**Alternatives Considered**:
1. **All validation in domain layer**
   - Rejected: Couples domain to validation framework, harder to test, violates clean architecture
2. **All validation in infrastructure layer**
   - Rejected: Business rules leak into UI layer, not reusable if CLI is replaced with API in Phase II+
3. **No validation** (trust user input)
   - Rejected: Violates spec requirements (FR-004, FR-007), poor user experience

**Validation Examples**:

**Infrastructure Layer** (CLI):
```python
try:
    choice = int(input("Enter your choice (1-7): "))
    if choice < 1 or choice > 7:
        print("✗ Error: Invalid choice. Please enter a number between 1 and 7.")
except ValueError:
    print("✗ Error: Invalid input. Please enter a number.")
```

**Application Layer** (TaskService):
```python
def add_task(self, title: str, description: str) -> Task:
    if not title or title.strip() == "":
        raise ValueError("Title cannot be empty")
    if len(title) > 100:
        raise ValueError("Title too long (max 100 characters)")
    if len(description) > 500:
        raise ValueError("Description too long (max 500 characters)")
    # ... create and save task
```

## 6. String Formatting for Output

**Question**: What string formatting approach should be used for display output?

**Decision**: f-strings (formatted string literals)

**Rationale**:
- Modern Python (3.6+) string formatting syntax
- Most readable and concise approach
- High performance (faster than %-formatting and .format())
- Supports inline expressions: `f"Task {task.id}: {task.title}"`
- Standard library feature (no external dependencies)

**Alternatives Considered**:
1. **%-formatting** (e.g., `"Task %d: %s" % (task.id, task.title)`)
   - Rejected: Older style, less readable, more error-prone
2. **.format()** method (e.g., `"Task {}: {}".format(task.id, task.title)`)
   - Rejected: More verbose than f-strings, no advantage
3. **External library** (e.g., tabulate for table formatting)
   - Rejected: External dependency violates Phase I constraint, manual formatting sufficient

**Example Usage**:
```python
# Success message
print(f"✓ Task added successfully! (ID: {task.id})")

# Error message
print(f"✗ Error: Task with ID {task_id} not found.")

# Table formatting
status = "[✓]" if task.completed else "[ ]"
print(f"{task.id:3} | {status:6} | {task.title:20} | {task.description}")
```

## 7. Error Handling Approach

**Question**: How should errors be communicated to the user?

**Decision**: Exceptions for business rule violations, None returns for "not found", error messages with ✗ prefix

**Rationale**:
- **Exceptions for validation errors**: TaskService raises `ValueError` for business rule violations (empty title, too long, etc.)
- **None for "not found"**: TaskService returns `None` when task ID doesn't exist (caller checks and handles)
- **CLI catches and displays**: Infrastructure layer catches exceptions, formats error messages, displays to user
- **Consistent format**: All errors prefixed with "✗ Error:" for visual consistency
- **Operations are idempotent**: Errors don't leave application in invalid state, always return to menu

**Error Message Format**:
- Success: `✓ {action} successfully! ({details})`
- Error: `✗ Error: {message}.`
- Info: Message without prefix (e.g., "No tasks found")

**Example Error Flow**:
```
User enters empty title
→ CLI passes "" to task_service.add_task()
→ TaskService validates title, raises ValueError("Title cannot be empty")
→ CLI catches ValueError, displays "✗ Error: Title cannot be empty."
→ CLI returns to main menu (no partial task created)
```

## Summary

All research questions have been resolved with concrete technical decisions:

1. **Task Entity**: Python dataclasses with type annotations
2. **Storage**: Dictionary keyed by task ID
3. **ID Generation**: Global counter starting from 1
4. **CLI Loop**: `while True` with try-except error handling
5. **Validation**: Multi-layer (Infrastructure: parsing, Application: business rules, Domain: none)
6. **String Formatting**: f-strings
7. **Error Handling**: Exceptions + None returns, consistent error message format

All decisions comply with:
- Phase I constraints (no persistence, no external dependencies, console-only)
- Constitutional principles (clean architecture, Python 3.11+, standard library only)
- Spec requirements (all 12 functional requirements addressed)

Ready for Phase 1 (Design & Contracts).
