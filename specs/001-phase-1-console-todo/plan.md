# Implementation Plan: Phase I - In-Memory Console Todo

**Branch**: `001-phase-1-console-todo` | **Date**: 2026-01-02 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-phase-1-console-todo/spec.md`

## Summary

Phase I delivers an in-memory Python console application for single-user task management with basic CRUD operations (Create, Read, Update, Delete) and task completion tracking. The application provides a menu-driven interface, stores tasks in memory during runtime with no persistence, and supports 5 core user stories prioritized from P1 (View Task List) to P5 (Delete Task). This implements the absolute minimum viable product for the Evolution of Todo project, establishing the foundation for future phases while strictly avoiding any features beyond Phase I scope.

**Technical Approach**: Single Python script using clean architecture principles with three layers (Domain, Application, Infrastructure), in-memory dictionary storage keyed by task ID, menu-driven CLI using standard library `input()` for user interaction, and comprehensive input validation with clear error messaging.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: Python standard library only (no external packages)
**Storage**: In-memory dictionary (no persistence)
**Testing**: pytest (optional, not required for Phase I per spec)
**Target Platform**: Cross-platform (Windows, macOS, Linux) - any environment with Python 3.11+ and terminal/console
**Project Type**: single (console application)
**Performance Goals**: <2s for view operations, <500ms for CRUD operations, handle 100+ tasks without degradation
**Constraints**: No persistence beyond runtime, single-user only, console-based interaction only, standard library only
**Scale/Scope**: Single-user console application, 100+ tasks capacity, ~5 user stories, ~260 lines of code estimated

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Phase I Compliance Verification

**✅ PASSED - All Gates Met**

| Constitutional Principle | Requirement | Phase I Compliance | Status |
|-------------------------|-------------|-------------------|--------|
| **I. Spec-Driven Development** | Must follow Constitution → Spec → Plan → Tasks → Implement sequence | Spec approved, now creating plan | ✅ PASS |
| **II. Agent Behavior Constraints** | No code without approved specs; no feature invention | Plan derives strictly from spec.md; no new features introduced | ✅ PASS |
| **III. Phase Isolation** | Phase I boundaries enforced; no future-phase features | Console-only, no persistence, no auth, no web/API, no multi-user | ✅ PASS |
| **IV. Technology Stack** | Python 3.11+ for backend | Python 3.11+ confirmed; standard library only | ✅ PASS |
| **V. Clean Architecture** | Domain → Application → Infrastructure layers | Three-layer architecture planned (see structure below) | ✅ PASS |
| **VI. Stateless Services** | N/A for Phase I (console app, not distributed service) | Console application with in-memory state (appropriate for Phase I) | ✅ PASS (N/A) |
| **VII. Cloud-Native Readiness** | Structured logging (JSON format) | Console application (structured logging deferred to Phase II+ per constitution) | ✅ PASS (Phase I exemption) |

**Quality Standards Verification**:

| Standard | Requirement | Phase I Approach | Status |
|----------|-------------|-----------------|--------|
| **Code Quality** | Ruff linting, mypy type checking, PEP 8 | Plan includes type hints, PEP 8 compliance, linting ready | ✅ PASS |
| **Testing** | Tests mandatory if specified in tasks.md | Spec does not require tests; implementation will proceed without test suite | ✅ PASS |
| **Performance** | <500ms for CRUD operations | In-memory operations (<1ms), user interaction dominates timing | ✅ PASS |
| **Security** | Input validation, no hardcoded secrets | Validates title non-empty, ID numeric/positive, menu choice in range | ✅ PASS |
| **Observability** | Structured logging (JSON) for Phase I | Console application uses print statements (appropriate for Phase I) | ✅ PASS |

**Phase Boundary Enforcement**:

**IN SCOPE** (Phase I):
- ✅ In-memory storage (dictionary)
- ✅ Console interface (menu-driven)
- ✅ Single user (no auth)
- ✅ Basic CRUD operations (add, view, update, delete, mark complete/incomplete)
- ✅ Input validation and error handling

**OUT OF SCOPE** (Future Phases):
- ❌ File persistence (Phase II+ only)
- ❌ Database storage (Phase II+ only)
- ❌ Web/HTTP API (Phase II+ only)
- ❌ Authentication (Phase II+ only)
- ❌ Multi-user support (Phase II+ only)
- ❌ Agent integration (Phase III+ only)
- ❌ Event streaming (Phase IV+ only)
- ❌ Containerization (Phase III+ only)

**Architecture Decision**: Clean architecture with stateful in-memory storage is appropriate for Phase I. Future phases will refactor storage layer (Phase II: persistence) and service layer (Phase IV: stateless services) while preserving domain logic.

## Project Structure

### Documentation (this feature)

```text
specs/001-phase-1-console-todo/
├── spec.md              # Feature specification (completed)
├── plan.md              # This file (implementation plan)
├── research.md          # Phase 0 research findings
├── data-model.md        # Phase 1 data model design
├── quickstart.md        # Phase 1 user guide
├── checklists/
│   └── requirements.md  # Spec quality checklist (completed)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
# Single project structure (Phase I)
src/
├── domain/
│   └── task.py          # Task entity (Domain layer)
├── application/
│   └── task_service.py  # Task business logic (Application layer)
├── infrastructure/
│   ├── task_repository.py  # In-memory storage (Infrastructure layer)
│   └── cli.py           # Console interface (Infrastructure layer)
└── main.py              # Application entry point

tests/
└── (empty for Phase I - tests not required per spec)

# Root level
README.md                # Project overview and setup instructions
requirements.txt         # Empty (standard library only)
.gitignore               # Python-specific ignores
```

**Structure Decision**: Selected "Option 1: Single project" structure from template. This is a simple console application with no frontend/backend split or mobile components. The clean architecture approach uses three directories under `src/` to enforce layer separation:

1. **`domain/`**: Task entity (pure Python class, no dependencies)
2. **`application/`**: TaskService with business logic (depends on domain only)
3. **infrastructure/`**: TaskRepository (in-memory storage) and CLI (user interface) - both depend on application/domain

This structure supports future phase evolution: Phase II can swap TaskRepository from in-memory to database without changing domain or application layers. Phase III+ can replace CLI with web API while preserving core logic.

## Phase 0: Outline & Research

### Research Findings

**Decision**: Use Python dataclasses for Task entity
**Rationale**: Dataclasses provide automatic `__init__`, `__repr__`, and `__eq__` methods with type annotations, reducing boilerplate while maintaining clean domain modeling. Standard library feature (no external dependency).
**Alternatives considered**:
- Plain class with manual `__init__`: More boilerplate, error-prone
- NamedTuple: Immutable (conflicts with update operation requirement)
- Pydantic BaseModel: External dependency (violates Phase I constraint)

**Decision**: Use dictionary keyed by task ID for in-memory storage
**Rationale**: O(1) lookups by ID, simple implementation, no persistence needed. Dictionary provides fast access for all CRUD operations and supports iteration for view-all functionality.
**Alternatives considered**:
- List: O(n) lookups by ID, slower for find/update/delete operations
- SQLite in-memory: Overkill for Phase I, adds complexity, violates "no database" constraint

**Decision**: Use global ID counter for task ID generation
**Rationale**: Simple sequential ID generation (1, 2, 3, ...) as specified in FR-003. Counter increments on each task creation, guaranteeing uniqueness within session.
**Alternatives considered**:
- UUID: Overkill, spec requires integer IDs starting from 1
- max(existing_ids) + 1: Works but requires scanning all tasks on each add

**Decision**: Use while-True menu loop with try-except for error handling
**Rationale**: Standard pattern for CLI applications. Loop continues until user selects "Exit" option. Try-except blocks catch ValueError for invalid input types, with specific validation for business rules (empty title, invalid ID, etc.).
**Alternatives considered**:
- Recursive menu calls: Risk stack overflow for long-running sessions
- Command-line arguments: Spec requires interactive menu, not single-command execution

**Decision**: Validate input at application layer, not domain layer
**Rationale**: Domain layer (Task entity) remains pure data structure. Application layer (TaskService) enforces business rules (title non-empty, ID exists, etc.). Infrastructure layer (CLI) handles user input parsing and formatting.
**Alternatives considered**:
- Validation in domain: Couples domain to validation logic, harder to test
- Validation in infrastructure only: Business rules leak into UI layer, not reusable

**Decision**: Use string formatting with f-strings for output display
**Rationale**: Modern Python (3.6+) string formatting, readable, performant. Spec shows formatted table output for task list view.
**Alternatives considered**:
- %-formatting: Older style, less readable
- .format(): More verbose than f-strings
- External library (tabulate): External dependency (violates constraint)

**Performance Considerations**:
- Dictionary operations: O(1) for get/set/delete, O(n) for iteration (view all)
- Expected scale: 100 tasks → <1ms for all operations
- User input dominates timing: Typing takes seconds, operations take microseconds
- Success criteria (<2s view, <500ms CRUD) easily met

**Security Considerations**:
- Input validation prevents:
  - Empty titles (business rule violation)
  - Non-integer IDs (ValueError caught)
  - Negative/zero IDs (business rule validation)
  - SQL injection: N/A (no database)
  - XSS: N/A (console only)
- No secrets involved (no auth, no persistence)

## Phase 1: Design & Contracts

### Data Model

See [data-model.md](./data-model.md) for complete entity definitions.

**Task Entity**:
```python
@dataclass
class Task:
    id: int                 # Unique positive integer, auto-generated
    title: str              # Required, 1-100 characters
    description: str        # Optional, 0-500 characters
    completed: bool         # Completion status, defaults to False
```

**Validation Rules**:
- `id`: Must be positive integer (≥1), assigned by system (not user-provided)
- `title`: Must be non-empty string, max length 100 characters
- `description`: Can be empty string, max length 500 characters
- `completed`: Boolean only (True/False)

**State Transitions**:
- **Created**: `completed = False` (default)
- **Mark Complete**: `completed = False → True`
- **Mark Incomplete**: `completed = True → False`
- **Updated**: Title and/or description change, completed status unchanged
- **Deleted**: Task removed from storage (no soft-delete)

### Architecture Layers

**Domain Layer** (`src/domain/`):
- **Entities**: Task (dataclass with id, title, description, completed)
- **No dependencies**: Pure Python, no imports outside standard library
- **Responsibility**: Define what a Task is (data structure only, no behavior)

**Application Layer** (`src/application/`):
- **Services**: TaskService (business logic for CRUD operations)
- **Dependencies**: domain layer (Task entity)
- **Responsibility**: Enforce business rules (title validation, ID existence checks), coordinate between infrastructure and domain
- **Methods**:
  - `add_task(title: str, description: str) -> Task`
  - `get_all_tasks() -> list[Task]`
  - `get_task(task_id: int) -> Task | None`
  - `update_task(task_id: int, title: str | None, description: str | None) -> Task`
  - `delete_task(task_id: int) -> bool`
  - `mark_task_complete(task_id: int) -> Task`
  - `mark_task_incomplete(task_id: int) -> Task`

**Infrastructure Layer** (`src/infrastructure/`):
- **Repository**: TaskRepository (in-memory storage using dictionary)
  - Dependencies: domain layer (Task entity)
  - Responsibility: Persist and retrieve tasks from memory
- **CLI**: ConsoleCLI (user interface, menu display, input parsing)
  - Dependencies: application layer (TaskService)
  - Responsibility: Display menus, read user input, format output, call service methods

**Flow Example** (Add Task):
1. CLI displays "Add Task" prompt, reads title and description from user
2. CLI calls `task_service.add_task(title, description)`
3. TaskService validates title (non-empty), generates next ID
4. TaskService creates Task entity with id, title, description, completed=False
5. TaskService calls `task_repository.save(task)`
6. TaskRepository stores task in dictionary `{task.id: task}`
7. TaskService returns Task to CLI
8. CLI displays "✓ Task added successfully! (ID: {task.id})"

### CLI Interface Contract

**Menu Structure**:
```
Main Menu:
1. View all tasks
2. Add a new task
3. Update a task
4. Delete a task
5. Mark task as complete
6. Mark task as incomplete
7. Exit
```

**Input/Output Contracts**:

**1. View All Tasks**:
- Input: Menu choice "1"
- Output:
  - If tasks exist: Formatted table with ID, Status, Title, Description, and summary count
  - If no tasks: "No tasks found"
- Errors: None (always succeeds)

**2. Add a New Task**:
- Input: Menu choice "2", then title (string), then description (string, optional)
- Output: Confirmation message "✓ Task added successfully! (ID: {id})"
- Errors:
  - Empty title: "✗ Error: Title cannot be empty. Please try again."
  - Title >100 chars: "✗ Error: Title too long (max 100 characters)."
  - Description >500 chars: "✗ Error: Description too long (max 500 characters)."

**3. Update a Task**:
- Input: Menu choice "3", then task ID (integer), then new title (optional), then new description (optional)
- Output: Confirmation message "✓ Task updated successfully!"
- Errors:
  - No tasks: "✗ Error: No tasks available to update."
  - Invalid ID: "✗ Error: Task with ID {id} not found."
  - Empty title: "✗ Error: Title cannot be empty."
  - Non-integer ID: "✗ Error: Invalid ID. Please enter a number."

**4. Delete a Task**:
- Input: Menu choice "4", then task ID (integer)
- Output: Confirmation message "✓ Task deleted successfully!"
- Errors:
  - No tasks: "✗ Error: No tasks available to delete."
  - Invalid ID: "✗ Error: Task with ID {id} not found."
  - Non-integer ID: "✗ Error: Invalid ID. Please enter a number."

**5. Mark Task as Complete**:
- Input: Menu choice "5", then task ID (integer)
- Output: Confirmation message "✓ Task marked as complete!"
- Errors:
  - No tasks: "✗ Error: No tasks available to mark."
  - Invalid ID: "✗ Error: Task with ID {id} not found."
  - Non-integer ID: "✗ Error: Invalid ID. Please enter a number."

**6. Mark Task as Incomplete**:
- Input: Menu choice "6", then task ID (integer)
- Output: Confirmation message "✓ Task marked as incomplete!"
- Errors:
  - No tasks: "✗ Error: No tasks available to mark."
  - Invalid ID: "✗ Error: Task with ID {id} not found."
  - Non-integer ID: "✗ Error: Invalid ID. Please enter a number."

**7. Exit**:
- Input: Menu choice "7"
- Output: "Goodbye!"
- Errors: None (always succeeds)

**Invalid Menu Choice**:
- Input: Any non-integer or integer outside 1-7 range
- Output: "✗ Error: Invalid choice. Please enter a number between 1 and 7."
- Behavior: Re-display menu and prompt again

### Error Handling Strategy

**Input Validation Errors** (Infrastructure Layer):
- Non-integer input for menu choice or task ID → Catch `ValueError`, display error, re-prompt
- Menu choice outside 1-7 range → Display error, re-prompt
- Non-integer task ID → Catch `ValueError`, display error, return to menu

**Business Rule Errors** (Application Layer):
- Empty title → Raise `ValueError("Title cannot be empty")`, caught by CLI, display error
- Title >100 chars → Raise `ValueError("Title too long (max 100 characters)")`, caught by CLI
- Description >500 chars → Raise `ValueError("Description too long (max 500 characters)")`, caught by CLI
- Task ID not found → Return None from service, CLI checks and displays "Task with ID {id} not found"
- Operation on empty task list → Service checks count, raises `ValueError("No tasks available to {operation}")`, caught by CLI

**Error Flow**:
1. CLI reads user input (may raise ValueError for non-numeric input)
2. CLI calls TaskService method (may raise ValueError for business rule violations)
3. CLI catches all errors, displays formatted error message with ✗ prefix
4. CLI returns to main menu (operations are idempotent, no partial state)

**Error Message Format**:
- Success: `✓ {action} successfully! ({details})`
- Error: `✗ Error: {message}.`
- Prompt: `Enter {field}: _` (with description if optional)

### User Guide

See [quickstart.md](./quickstart.md) for complete usage instructions.

**Quick Start**:
1. Ensure Python 3.11+ installed: `python --version`
2. Clone repository and navigate to project root
3. Run application: `python src/main.py`
4. Select menu options by entering numbers 1-7
5. Follow prompts for each operation
6. Exit with option 7 (all data lost on exit - expected behavior)

**Example Session**:
```
$ python src/main.py
Welcome to Phase I Todo List Manager
====================================

Main Menu:
1. View all tasks
2. Add a new task
3. Update a task
4. Delete a task
5. Mark task as complete
6. Mark task as incomplete
7. Exit

Enter your choice (1-7): 2

--- Add New Task ---
Enter task title: Buy groceries
Enter task description (optional): Milk, eggs, bread

✓ Task added successfully! (ID: 1)

[Menu repeats]

Enter your choice (1-7): 1

--- Task List ---
ID | Status | Title              | Description
---+--------+--------------------+------------------------
1  | [ ]    | Buy groceries      | Milk, eggs, bread

Total: 1 task (0 complete, 1 incomplete)

[Menu repeats]

Enter your choice (1-7): 7

Goodbye!
```

## Complexity Tracking

> **No constitutional violations detected. This section is empty as all principles are satisfied.**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| None | N/A | N/A |

**Justification**: Phase I implementation fully complies with all constitutional principles:
- Clean architecture (three layers) enforced
- No external dependencies (standard library only)
- Phase I boundaries respected (no persistence, no auth, no web/API)
- Stateful in-memory storage appropriate for Phase I (Phase IV+ will require stateless refactor)
- No complexity violations requiring justification

## Post-Design Constitution Check

*Re-verification after Phase 1 design completion.*

**✅ PASSED - All Gates Still Met After Design**

| Principle | Pre-Design Status | Post-Design Status | Change |
|-----------|------------------|-------------------|--------|
| Spec-Driven Development | ✅ PASS | ✅ PASS | No change |
| Agent Behavior Constraints | ✅ PASS | ✅ PASS | No change - design derives strictly from spec |
| Phase Isolation | ✅ PASS | ✅ PASS | No change - no future-phase features in design |
| Technology Stack | ✅ PASS | ✅ PASS | No change - Python 3.11+, standard library only |
| Clean Architecture | ✅ PASS | ✅ PASS | Confirmed - three-layer architecture designed |
| Stateless Services | ✅ PASS (N/A) | ✅ PASS (N/A) | No change - Phase I exemption applies |
| Cloud-Native Readiness | ✅ PASS (Phase I exemption) | ✅ PASS (Phase I exemption) | No change - console app appropriate |

**Design Additions** (all compliant):
- Dataclass-based Task entity (domain layer)
- TaskService with 7 business methods (application layer)
- TaskRepository with dictionary storage (infrastructure layer)
- ConsoleCLI with menu loop (infrastructure layer)
- Input validation and error handling strategy defined
- No external dependencies introduced
- No future-phase features introduced

**Ready for**: `/sp.tasks` - Generate implementation tasks based on this plan.

## Summary

Phase I technical plan complete. The implementation uses clean architecture with three layers (Domain: Task entity, Application: TaskService, Infrastructure: TaskRepository + CLI), in-memory dictionary storage keyed by task ID, and a menu-driven console interface. All constitutional requirements are met, no violations detected. The design supports future phase evolution while maintaining Phase I simplicity. Ready for task generation.
