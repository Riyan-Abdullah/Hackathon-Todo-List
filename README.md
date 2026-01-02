# Phase I Todo List Manager

An in-memory console-based todo list application built with Python. Part of the "Evolution of Todo" project.

## Overview

Phase I provides a simple, interactive command-line interface for managing personal tasks. All data is stored in memory and lost when the application exits (no persistence in this phase).

### Features

- ✅ Add new tasks with title and description
- ✅ View all tasks with completion status
- ✅ Update task title and description
- ✅ Delete tasks
- ✅ Mark tasks as complete or incomplete
- ✅ Menu-driven interface (no commands to memorize)
- ✅ Input validation and clear error messages

### Limitations

⚠️ **Important**: This is Phase I - all data is stored in memory only. When you exit the application, all tasks are lost.

**Not included in Phase I**:
- No data persistence (no files, no database)
- No authentication or user accounts
- No web interface
- No network features
- No advanced task features (due dates, priorities, tags, etc.)

These features will be added in Phase II and beyond.

## Prerequisites

- **Python 3.11 or higher**
- **Terminal/Console** access
- **No external dependencies** (uses Python standard library only)

### Check Python Version

```bash
python --version
# or
python3 --version
```

Expected output: `Python 3.11.x` or higher

## Installation

### 1. Clone Repository

```bash
git clone <repository-url>
cd Todo_List
```

### 2. Verify Project Structure

```bash
ls -la src/
```

Expected structure:
```
src/
├── domain/
│   └── task.py
├── application/
│   └── task_service.py
├── infrastructure/
│   ├── task_repository.py
│   └── cli.py
└── main.py
```

### 3. No Dependencies to Install

Phase I uses only Python standard library. No `pip install` needed!

## Running the Application

### Start Application

```bash
cd src
python main.py
# or on some systems
python3 main.py
```

### Expected Welcome Screen

```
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

Enter your choice (1-7): _
```

### Exit Application

Select option `7` from the main menu, or press `Ctrl+C` to force quit.

**Remember**: All tasks are lost when you exit!

## Usage Examples

### Example 1: Add and View Tasks

```
Enter your choice (1-7): 2

--- Add New Task ---
Enter task title: Buy groceries
Enter task description (optional): Milk, eggs, bread

[OK] Task added successfully! (ID: 1)

Enter your choice (1-7): 1

--- Task List ---
ID | Status | Title              | Description
---+--------+--------------------+------------------------
1  | [ ]    | Buy groceries      | Milk, eggs, bread

Total: 1 task(s) (0 complete, 1 incomplete)
```

### Example 2: Mark Task Complete

```
Enter your choice (1-7): 5

--- Mark Task as Complete ---
Enter task ID: 1

[OK] Task marked as complete!

Enter your choice (1-7): 1

--- Task List ---
ID | Status | Title              | Description
---+--------+--------------------+------------------------
1  | [X]    | Buy groceries      | Milk, eggs, bread

Total: 1 task(s) (1 complete, 0 incomplete)
```

### Example 3: Update Task

```
Enter your choice (1-7): 3

--- Update Task ---
Enter task ID: 1
Enter new title (leave empty to keep current):
Enter new description (leave empty to keep current): Milk, eggs, bread, coffee

[OK] Task updated successfully!
```

### Example 4: Delete Task

```
Enter your choice (1-7): 4

--- Delete Task ---
Enter task ID: 1

[OK] Task deleted successfully!
```

## Menu Options Reference

1. **View all tasks**: Display all tasks with completion status
2. **Add a new task**: Create new task with title and optional description
3. **Update a task**: Modify task title and/or description
4. **Delete a task**: Permanently remove a task
5. **Mark task as complete**: Change status to complete [X]
6. **Mark task as incomplete**: Change status to incomplete [ ]
7. **Exit**: Close the application (all data will be lost)

## Error Handling

The application validates all input and displays clear error messages:

- **Empty title**: "[ERROR] Error: Title cannot be empty"
- **Title too long**: "[ERROR] Error: Title too long (max 100 characters)"
- **Description too long**: "[ERROR] Error: Description too long (max 500 characters)"
- **Invalid ID**: "[ERROR] Error: Task with ID X not found"
- **Invalid menu choice**: "[ERROR] Error: Invalid choice. Please enter a number between 1 and 7"
- **Non-numeric input**: "[ERROR] Error: Invalid ID. Please enter a number"

## Architecture

Phase I follows clean architecture principles with three layers:

- **Domain Layer** (`src/domain/`): Task entity (pure Python dataclass)
- **Application Layer** (`src/application/`): TaskService (business logic and validation)
- **Infrastructure Layer** (`src/infrastructure/`): TaskRepository (in-memory storage), ConsoleCLI (user interface)

This structure enables future phases to add persistence and web interfaces without changing core business logic.

## Troubleshooting

**Application won't start**:
1. Verify Python version: `python --version` (must be ≥3.11)
2. Navigate to src directory: `cd src`
3. Verify main.py exists: `ls main.py` (or `dir main.py` on Windows)
4. Run application: `python main.py` (or try `python3 main.py`)

**Task status indicators**:
- Complete tasks are shown with [X]
- Incomplete tasks are shown with [ ]
- Success messages are prefixed with [OK]
- Error messages are prefixed with [ERROR]

## Project Status

**Current Phase**: Phase I (In-Memory Console Application) ✅ Complete

**Roadmap**:
- **Phase II**: Web interface, database persistence, authentication
- **Phase III**: AI agent integration
- **Phase IV**: Multi-agent orchestration
- **Phase V**: Distributed multi-tenant system

For detailed documentation, see `specs/001-phase-1-console-todo/quickstart.md`

## Contributing

This project follows Spec-Driven Development (SDD). All changes must:
1. Update specification first
2. Get approval
3. Update plan and tasks
4. Then implement

See `.specify/memory/constitution.md` for complete governance rules.

## License

Part of the Evolution of Todo project.
