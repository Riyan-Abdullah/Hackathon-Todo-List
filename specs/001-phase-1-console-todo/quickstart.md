# Quick Start Guide: Phase I Console Todo Application

**Date**: 2026-01-02
**Feature**: 001-phase-1-console-todo
**Version**: Phase I (In-Memory Console Application)

## Overview

Phase I Todo List Manager is a simple, in-memory console application for managing personal tasks. It provides basic CRUD operations (Create, Read, Update, Delete) plus task completion tracking through an interactive menu interface.

**Key Features**:
- ✓ Add new tasks with title and description
- ✓ View all tasks with completion status
- ✓ Update task title and description
- ✓ Delete tasks
- ✓ Mark tasks as complete or incomplete
- ✓ Menu-driven interface (no commands to memorize)

**Important**: All data is stored in memory and will be **lost when the application exits**. Phase I does not support persistence.

## Prerequisites

- **Python 3.11 or higher** installed on your system
- **Terminal/Console** access (Command Prompt on Windows, Terminal on macOS/Linux)
- **No external dependencies** required (uses Python standard library only)

### Check Python Version

```bash
python --version
# or
python3 --version
```

Expected output: `Python 3.11.x` or higher

If Python is not installed or version is <3.11:
- **Windows**: Download from [python.org](https://python.org)
- **macOS**: Use Homebrew: `brew install python@3.11`
- **Linux**: Use package manager: `sudo apt install python3.11` (Debian/Ubuntu)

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
python src/main.py
# or on some systems
python3 src/main.py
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
Enter task description (optional): Milk, eggs, bread, coffee

✓ Task added successfully! (ID: 1)

[Menu repeats]

Enter your choice (1-7): 2

--- Add New Task ---
Enter task title: Call dentist
Enter task description (optional): Schedule annual checkup

✓ Task added successfully! (ID: 2)

[Menu repeats]

Enter your choice (1-7): 1

--- Task List ---
ID | Status | Title              | Description
---+--------+--------------------+------------------------
1  | [ ]    | Buy groceries      | Milk, eggs, bread, coffee
2  | [ ]    | Call dentist       | Schedule annual checkup

Total: 2 tasks (0 complete, 2 incomplete)
```

### Example 2: Mark Task Complete

```
Enter your choice (1-7): 5

--- Mark Task as Complete ---
Enter task ID: 1

✓ Task marked as complete!

[Menu repeats]

Enter your choice (1-7): 1

--- Task List ---
ID | Status | Title              | Description
---+--------+--------------------+------------------------
1  | [✓]    | Buy groceries      | Milk, eggs, bread, coffee
2  | [ ]    | Call dentist       | Schedule annual checkup

Total: 2 tasks (1 complete, 1 incomplete)
```

### Example 3: Update Task

```
Enter your choice (1-7): 3

--- Update Task ---
Enter task ID: 2
Enter new title (leave empty to keep current):
Enter new description (leave empty to keep current): Schedule checkup and cleaning

✓ Task updated successfully!

[Menu repeats]

Enter your choice (1-7): 1

--- Task List ---
ID | Status | Title              | Description
---+--------+--------------------+------------------------
1  | [✓]    | Buy groceries      | Milk, eggs, bread, coffee
2  | [ ]    | Call dentist       | Schedule checkup and cleaning

Total: 2 tasks (1 complete, 1 incomplete)
```

### Example 4: Delete Task

```
Enter your choice (1-7): 4

--- Delete Task ---
Enter task ID: 1

✓ Task deleted successfully!

[Menu repeats]

Enter your choice (1-7): 1

--- Task List ---
ID | Status | Title              | Description
---+--------+--------------------+------------------------
2  | [ ]    | Call dentist       | Schedule checkup and cleaning

Total: 1 task (0 complete, 1 incomplete)
```

### Example 5: Empty Task List

```
Enter your choice (1-7): 1

--- Task List ---
No tasks found.
```

## Menu Options Reference

### 1. View All Tasks

**Purpose**: Display all tasks with ID, completion status, title, and description

**Input**: None (just select option 1)

**Output**:
- If tasks exist: Formatted table with task details and summary count
- If no tasks: "No tasks found" message

**Errors**: None (always succeeds)

### 2. Add a New Task

**Purpose**: Create a new task with title and optional description

**Input**:
- Task title (required, 1-100 characters)
- Task description (optional, 0-500 characters)

**Output**: Confirmation with auto-generated task ID

**Errors**:
- Empty title: "✗ Error: Title cannot be empty. Please try again."
- Title >100 chars: "✗ Error: Title too long (max 100 characters)."
- Description >500 chars: "✗ Error: Description too long (max 500 characters)."

### 3. Update a Task

**Purpose**: Modify task title and/or description

**Input**:
- Task ID (integer)
- New title (optional - leave empty to keep current)
- New description (optional - leave empty to keep current)

**Output**: Confirmation message

**Errors**:
- No tasks: "✗ Error: No tasks available to update."
- Invalid ID: "✗ Error: Task with ID {id} not found."
- Empty title: "✗ Error: Title cannot be empty."
- Non-integer ID: "✗ Error: Invalid ID. Please enter a number."

### 4. Delete a Task

**Purpose**: Permanently remove a task from the list

**Input**: Task ID (integer)

**Output**: Confirmation message

**Errors**:
- No tasks: "✗ Error: No tasks available to delete."
- Invalid ID: "✗ Error: Task with ID {id} not found."
- Non-integer ID: "✗ Error: Invalid ID. Please enter a number."

**Note**: Deleted task IDs are not reused. Next new task gets next sequential ID.

### 5. Mark Task as Complete

**Purpose**: Change task status from incomplete to complete

**Input**: Task ID (integer)

**Output**: Confirmation message

**Errors**:
- No tasks: "✗ Error: No tasks available to mark."
- Invalid ID: "✗ Error: Task with ID {id} not found."
- Non-integer ID: "✗ Error: Invalid ID. Please enter a number."

**Note**: Can mark already-complete task as complete (no error, idempotent operation)

### 6. Mark Task as Incomplete

**Purpose**: Change task status from complete to incomplete

**Input**: Task ID (integer)

**Output**: Confirmation message

**Errors**:
- No tasks: "✗ Error: No tasks available to mark."
- Invalid ID: "✗ Error: Task with ID {id} not found."
- Non-integer ID: "✗ Error: Invalid ID. Please enter a number."

**Note**: Can mark already-incomplete task as incomplete (no error, idempotent operation)

### 7. Exit

**Purpose**: Close the application

**Input**: None (just select option 7)

**Output**: "Goodbye!" message

**Errors**: None (always succeeds)

**Warning**: All task data is lost when exiting (no persistence in Phase I)

## Error Handling

### Common Errors and Solutions

**Error**: `python: command not found`
- **Solution**: Python not installed or not in PATH. Install Python 3.11+ and add to PATH.

**Error**: `ModuleNotFoundError: No module named 'src'`
- **Solution**: Run command from project root directory (Todo_List/), not from src/ subdirectory.

**Error**: `SyntaxError: invalid syntax`
- **Solution**: Python version <3.11. Upgrade to Python 3.11 or higher.

**Error**: `ValueError: invalid literal for int()`
- **Solution**: You entered non-numeric input when prompted for menu choice or task ID. Enter numbers only.

**User Input Error**: `✗ Error: Invalid choice. Please enter a number between 1 and 7.`
- **Solution**: You entered a number outside the 1-7 range. Enter a valid menu option.

**User Input Error**: `✗ Error: Title cannot be empty.`
- **Solution**: Task titles are required. Enter at least one character for the title.

**User Input Error**: `✗ Error: Task with ID {id} not found.`
- **Solution**: You referenced a task that doesn't exist (deleted or never created). Use option 1 to view current task IDs.

## Tips and Best Practices

1. **View tasks frequently**: Use option 1 to see current task IDs before updating, deleting, or marking tasks.

2. **Descriptive titles**: Keep titles short but meaningful (e.g., "Buy groceries" not "TODO").

3. **Use descriptions for details**: Add context in descriptions (e.g., "Milk, eggs, bread, coffee").

4. **Mark complete when done**: Use options 5/6 to track progress (visual distinction with [✓] vs [ ]).

5. **Delete finished tasks**: Clean up completed tasks you no longer need.

6. **Empty description is OK**: Press Enter to skip description if task title is self-explanatory.

7. **Task IDs are sequential**: IDs start at 1 and increment. Deleted IDs are not reused.

8. **Data is ephemeral**: Remember that all tasks are lost when you exit! Phase I has no persistence.

## Performance Expectations

Phase I is designed to meet these success criteria (from spec):

- **View tasks**: <2 seconds from menu selection
- **Add task**: <30 seconds (including typing)
- **Mark complete/incomplete**: <10 seconds
- **Update task**: <30 seconds
- **Delete task**: <10 seconds
- **Capacity**: 100+ tasks without performance degradation
- **Error clarity**: 100% of errors display clear, actionable messages
- **First-attempt success**: 90% of operations succeed on first try

Actual performance is typically <1ms for all operations (user typing dominates timing).

## Limitations (Phase I)

Phase I is intentionally simple. The following features are **not supported**:

- ❌ Data persistence (all data lost on exit)
- ❌ File storage or database
- ❌ Multiple users or authentication
- ❌ Web interface or HTTP API
- ❌ Search or filtering
- ❌ Task categories, tags, or priorities
- ❌ Due dates or reminders
- ❌ Task reordering or custom sort
- ❌ Undo/redo operations
- ❌ Export/import functionality

These features will be added in **Phase II+** per the Evolution of Todo roadmap.

## Troubleshooting

**Application won't start**:
1. Verify Python version: `python --version` (must be ≥3.11)
2. Verify working directory: `pwd` (should be Todo_List/)
3. Verify src/main.py exists: `ls src/main.py`
4. Try alternate Python command: `python3 src/main.py`

**Unicode characters not displaying correctly** (e.g., ✓ symbol):
- **Windows**: Use Windows Terminal (not Command Prompt) or set console to UTF-8
- **macOS/Linux**: Modern terminals support Unicode by default

**Can't exit application**:
- Select option 7 from menu
- Or press `Ctrl+C` to force quit (data still lost)

## Support and Feedback

Phase I is the foundation for the Evolution of Todo project. Future phases will add:
- **Phase II**: Web interface, database persistence, authentication
- **Phase III**: AI agent integration
- **Phase IV**: Multi-agent orchestration
- **Phase V**: Distributed multi-tenant system

For issues, questions, or feedback, refer to project documentation or contact the development team.

## Summary

Phase I Console Todo Application provides a simple, effective way to manage tasks from the command line. Key takeaways:

- ✓ Menu-driven (no commands to memorize)
- ✓ 5 core operations (add, view, update, delete, mark complete/incomplete)
- ✓ Standard Python library only (no dependencies)
- ✓ Fast (<2s for any operation)
- ⚠ No persistence (data lost on exit)

Start the application with `python src/main.py` and follow the interactive prompts!
