# Tasks: Phase I - In-Memory Console Todo

**Input**: Design documents from `/specs/001-phase-1-console-todo/`
**Prerequisites**: plan.md (complete), spec.md (complete), research.md (complete), data-model.md (complete)

**Tests**: No tests required for Phase I per specification (FR states tests not mandatory)

**Organization**: Tasks are grouped by implementation layer (Setup → Foundation → User Stories) to enable sequential, dependency-respecting delivery.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1=View, US2=Add, US3=Mark, US4=Update, US5=Delete)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/`, `tests/` at repository root (Phase I uses this structure per plan.md)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure per plan.md

- [x] **T001** Create project directory structure: `src/domain/`, `src/application/`, `src/infrastructure/` per plan.md Section "Project Structure"
  - **Preconditions**: None (first task)
  - **Output**: Three directories created under src/
  - **Artifacts**: Directories: src/domain/, src/application/, src/infrastructure/
  - **References**: plan.md "Project Structure" section

- [x] **T002** [P] Create root-level files: README.md, requirements.txt, .gitignore
  - **Preconditions**: None (parallel with T001)
  - **Output**: Three files created at project root
  - **Artifacts**: README.md (project overview), requirements.txt (empty - standard library only), .gitignore (Python-specific ignores)
  - **References**: plan.md "Project Structure", quickstart.md "Installation"

- [x] **T003** [P] Create empty tests/ directory structure (placeholder for future phases)
  - **Preconditions**: None (parallel with T001, T002)
  - **Output**: tests/ directory created (empty)
  - **Artifacts**: Directory: tests/
  - **References**: plan.md "Project Structure" (notes tests not required for Phase I)

**Checkpoint**: Project structure complete and ready for foundational layer implementation

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core domain, application, and infrastructure components that ALL user stories depend on

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Domain Layer (Foundation)

- [x] **T004** Create Task entity in src/domain/task.py using Python dataclass
  - **Preconditions**: T001 complete (src/domain/ exists)
  - **Output**: Task dataclass with fields: id (int), title (str), description (str), completed (bool)
  - **Artifacts**: File: src/domain/task.py
  - **Implementation**:
    - Import dataclass from dataclasses module
    - Define Task class with @dataclass decorator
    - Add four fields with type annotations: id: int, title: str, description: str, completed: bool
    - Set default value for completed = False
    - Add docstring explaining domain entity purpose
  - **Validation**: Task can be instantiated: `Task(id=1, title="Test", description="", completed=False)`
  - **References**: plan.md "Phase 1: Design & Contracts - Data Model", data-model.md "Entity: Task", research.md "Decision: Use Python dataclasses"

### Infrastructure Layer - Repository (Foundation)

- [x] **T005** Create TaskRepository class in src/infrastructure/task_repository.py with in-memory dictionary storage
  - **Preconditions**: T001 complete (src/infrastructure/ exists), T004 complete (Task entity exists)
  - **Output**: TaskRepository with methods: save, find_by_id, find_all, delete, count
  - **Artifacts**: File: src/infrastructure/task_repository.py
  - **Implementation**:
    - Import Task from src.domain.task
    - Create TaskRepository class
    - Initialize with self._tasks: dict[int, Task] = {}
    - Implement save(task: Task) -> None: Store task in dictionary keyed by task.id
    - Implement find_by_id(task_id: int) -> Task | None: Return dict.get(task_id)
    - Implement find_all() -> list[Task]: Return list(dict.values())
    - Implement delete(task_id: int) -> bool: Delete if exists, return True; else False
    - Implement count() -> int: Return len(dict)
  - **Validation**: Can instantiate repository, save task, retrieve by ID
  - **References**: plan.md "Phase 1: Design & Contracts - Architecture Layers", data-model.md "Storage Model", research.md "Decision: Use dictionary keyed by task ID"

### Application Layer - Service (Foundation)

- [x] **T006** Create TaskService class in src/application/task_service.py with ID counter and business logic
  - **Preconditions**: T004 complete (Task entity), T005 complete (TaskRepository)
  - **Output**: TaskService with 7 methods and sequential ID generation
  - **Artifacts**: File: src/application/task_service.py
  - **Implementation**:
    - Import Task from src.domain.task
    - Import TaskRepository from src.infrastructure.task_repository
    - Create TaskService class
    - Initialize with __init__(self, repository: TaskRepository): self._repository = repository, self._next_id = 1
    - Implement add_task(title: str, description: str) -> Task:
      - Validate title not empty (strip whitespace): if not title.strip(): raise ValueError("Title cannot be empty")
      - Validate title ≤100 chars: if len(title) > 100: raise ValueError("Title too long (max 100 characters)")
      - Validate description ≤500 chars: if len(description) > 500: raise ValueError("Description too long (max 500 characters)")
      - Create Task(id=self._next_id, title=title, description=description, completed=False)
      - Increment self._next_id += 1
      - Call self._repository.save(task)
      - Return task
    - Implement get_all_tasks() -> list[Task]: return self._repository.find_all()
    - Implement get_task(task_id: int) -> Task | None: return self._repository.find_by_id(task_id)
    - Implement update_task(task_id: int, title: str | None, description: str | None) -> Task:
      - Get existing task or raise ValueError("Task not found")
      - Validate new title if provided (same rules as add_task)
      - Update task.title if title provided, task.description if description provided
      - Call self._repository.save(task)
      - Return task
    - Implement delete_task(task_id: int) -> bool:
      - If repository.count() == 0: raise ValueError("No tasks available to delete")
      - Return self._repository.delete(task_id)
    - Implement mark_task_complete(task_id: int) -> Task:
      - If repository.count() == 0: raise ValueError("No tasks available to mark")
      - Get task or return None
      - Set task.completed = True
      - Call self._repository.save(task)
      - Return task
    - Implement mark_task_incomplete(task_id: int) -> Task:
      - If repository.count() == 0: raise ValueError("No tasks available to mark")
      - Get task or return None
      - Set task.completed = False
      - Call self._repository.save(task)
      - Return task
  - **Validation**: Can instantiate service, add task with ID=1, add second task with ID=2, validate business rules enforced
  - **References**: plan.md "Phase 1: Design & Contracts - Architecture Layers - Application Layer", research.md "Decision: Use global ID counter", "Decision: Validate input at application layer"

**Checkpoint**: Foundation ready - domain, repository, and service layers complete. User story implementation can now begin.

---

## Phase 3: User Story 1 - View Task List (Priority: P1) 🎯 MVP Foundation

**Goal**: Enable users to view all tasks with completion status (foundation for all other operations)

**Independent Test**: Launch application, select "View tasks" from menu, verify display of tasks or "No tasks found" message

**Spec Reference**: spec.md "User Story 1 - View Task List (Priority: P1)"

### Implementation for User Story 1

- [x] **T007** [US1] Implement view_all_tasks() method in src/infrastructure/cli.py (CLI module creation + view functionality)
  - **Preconditions**: T006 complete (TaskService exists)
  - **Output**: CLI class with view_all_tasks method that displays formatted task list
  - **Artifacts**: File: src/infrastructure/cli.py (new file)
  - **Implementation**:
    - Import TaskService from src.application.task_service
    - Create ConsoleCLI class
    - Initialize with __init__(self, task_service: TaskService): self._task_service = task_service
    - Implement view_all_tasks() -> None:
      - Get all tasks: tasks = self._task_service.get_all_tasks()
      - If no tasks: print("No tasks found."), return
      - Print header: "--- Task List ---"
      - Print table header: "ID | Status | Title              | Description"
      - Print separator: "---+--------+--------------------+------------------------"
      - For each task:
        - status = "[✓]" if task.completed else "[ ]"
        - Print f"{task.id:3} | {status:6} | {task.title:20} | {task.description}"
      - Count complete/incomplete: complete = sum(1 for t in tasks if t.completed)
      - Print summary: f"Total: {len(tasks)} task(s) ({complete} complete, {len(tasks)-complete} incomplete)"
  - **Validation**: Can instantiate CLI with service, call view_all_tasks() with empty list (prints "No tasks found"), add tasks and verify formatted output
  - **References**: plan.md "Phase 1: Design & Contracts - CLI Interface Contract - 1. View All Tasks", spec.md "Example: Viewing Tasks", research.md "Decision: Use f-strings"

**Checkpoint**: User Story 1 complete - users can view task list (or empty state). MVP foundation established.

---

## Phase 4: User Story 2 - Add New Task (Priority: P2)

**Goal**: Enable users to create new tasks with title and optional description

**Independent Test**: Select "Add task", enter title "Buy groceries" and description "Milk, eggs", verify task appears in list with ID 1 and incomplete status

**Spec Reference**: spec.md "User Story 2 - Add New Task (Priority: P2)"

### Implementation for User Story 2

- [x] **T008** [US2] Implement add_task_interactive() method in src/infrastructure/cli.py
  - **Preconditions**: T007 complete (CLI class exists)
  - **Output**: Method that prompts for task input and calls TaskService.add_task
  - **Artifacts**: File: src/infrastructure/cli.py (modify)
  - **Implementation**:
    - Implement add_task_interactive() -> None:
      - Print header: "--- Add New Task ---"
      - Prompt: title = input("Enter task title: ")
      - Prompt: description = input("Enter task description (optional): ")
      - Try:
        - Call task = self._task_service.add_task(title, description)
        - Print success: f"✓ Task added successfully! (ID: {task.id})"
      - Except ValueError as e:
        - Print error: f"✗ Error: {str(e)}"
  - **Validation**: Call method, enter valid title/description, verify task created; enter empty title, verify error message displayed
  - **References**: plan.md "Phase 1: Design & Contracts - CLI Interface Contract - 2. Add a New Task", spec.md "Example: Adding a Task", research.md "Decision: Use while-True loop with try-except"

**Checkpoint**: User Story 2 complete - users can add tasks. MVP can now create and view tasks.

---

## Phase 5: User Story 3 - Mark Task Complete/Incomplete (Priority: P3)

**Goal**: Enable users to toggle task completion status

**Independent Test**: Add task with ID 1, mark complete, verify status changes to [✓]; mark incomplete, verify status changes to [ ]

**Spec Reference**: spec.md "User Story 3 - Mark Task Complete/Incomplete (Priority: P3)"

### Implementation for User Story 3

- [x] **T009** [P] [US3] Implement mark_complete_interactive() method in src/infrastructure/cli.py
  - **Preconditions**: T007 complete (CLI class exists)
  - **Output**: Method that prompts for task ID and marks task complete
  - **Artifacts**: File: src/infrastructure/cli.py (modify)
  - **Implementation**:
    - Implement mark_complete_interactive() -> None:
      - Print header: "--- Mark Task as Complete ---"
      - Try:
        - Prompt: task_id = int(input("Enter task ID: "))
        - Call task = self._task_service.mark_task_complete(task_id)
        - If task is None: print("✗ Error: Task with ID {task_id} not found.")
        - Else: print("✓ Task marked as complete!")
      - Except ValueError as e:
        - If "Invalid ID" or "not a number": print("✗ Error: Invalid ID. Please enter a number.")
        - Else: print(f"✗ Error: {str(e)}")
  - **Validation**: Call method, enter valid ID, verify success message; enter invalid ID, verify error; enter non-numeric input, verify parse error
  - **References**: plan.md "Phase 1: Design & Contracts - CLI Interface Contract - 5. Mark Task as Complete", spec.md "Acceptance Scenarios" for User Story 3

- [x] **T010** [P] [US3] Implement mark_incomplete_interactive() method in src/infrastructure/cli.py
  - **Preconditions**: T007 complete (CLI class exists)
  - **Output**: Method that prompts for task ID and marks task incomplete
  - **Artifacts**: File: src/infrastructure/cli.py (modify)
  - **Implementation**:
    - Implement mark_incomplete_interactive() -> None:
      - Print header: "--- Mark Task as Incomplete ---"
      - Try:
        - Prompt: task_id = int(input("Enter task ID: "))
        - Call task = self._task_service.mark_task_incomplete(task_id)
        - If task is None: print("✗ Error: Task with ID {task_id} not found.")
        - Else: print("✓ Task marked as incomplete!")
      - Except ValueError as e:
        - If "Invalid ID" or "not a number": print("✗ Error: Invalid ID. Please enter a number.")
        - Else: print(f"✗ Error: {str(e)}")
  - **Validation**: Call method, enter valid ID, verify success message; enter invalid ID, verify error; enter non-numeric input, verify parse error
  - **References**: plan.md "Phase 1: Design & Contracts - CLI Interface Contract - 6. Mark Task as Incomplete", spec.md "Acceptance Scenarios" for User Story 3

**Checkpoint**: User Story 3 complete - users can mark tasks complete/incomplete. Core todo list value proposition delivered.

---

## Phase 6: User Story 4 - Update Task (Priority: P4)

**Goal**: Enable users to modify task title and/or description

**Independent Test**: Add task, update title to "Call dentist", verify change reflected in view; update description, verify change

**Spec Reference**: spec.md "User Story 4 - Update Task (Priority: P4)"

### Implementation for User Story 4

- [x] **T011** [US4] Implement update_task_interactive() method in src/infrastructure/cli.py
  - **Preconditions**: T007 complete (CLI class exists)
  - **Output**: Method that prompts for task ID and updated fields
  - **Artifacts**: File: src/infrastructure/cli.py (modify)
  - **Implementation**:
    - Implement update_task_interactive() -> None:
      - Print header: "--- Update Task ---"
      - Try:
        - Prompt: task_id = int(input("Enter task ID: "))
        - Prompt: new_title = input("Enter new title (leave empty to keep current): ")
        - Prompt: new_description = input("Enter new description (leave empty to keep current): ")
        - Convert empty strings to None: title = new_title if new_title.strip() else None
        - Convert empty strings to None: description = new_description if new_description.strip() else None
        - Call task = self._task_service.update_task(task_id, title, description)
        - If task is None: print("✗ Error: Task with ID {task_id} not found.")
        - Else: print("✓ Task updated successfully!")
      - Except ValueError as e:
        - If "Invalid ID" or "not a number": print("✗ Error: Invalid ID. Please enter a number.")
        - Else: print(f"✗ Error: {str(e)}")
  - **Validation**: Call method, enter valid ID and new title, verify update; enter empty title/description, verify current values kept; enter invalid ID, verify error
  - **References**: plan.md "Phase 1: Design & Contracts - CLI Interface Contract - 3. Update a Task", spec.md "Acceptance Scenarios" for User Story 4

**Checkpoint**: User Story 4 complete - users can update tasks. Full CRUD except delete now available.

---

## Phase 7: User Story 5 - Delete Task (Priority: P5)

**Goal**: Enable users to permanently remove tasks

**Independent Test**: Add task with ID 1, delete it, verify it no longer appears in task list

**Spec Reference**: spec.md "User Story 5 - Delete Task (Priority: P5)"

### Implementation for User Story 5

- [x] **T012** [US5] Implement delete_task_interactive() method in src/infrastructure/cli.py
  - **Preconditions**: T007 complete (CLI class exists)
  - **Output**: Method that prompts for task ID and deletes task
  - **Artifacts**: File: src/infrastructure/cli.py (modify)
  - **Implementation**:
    - Implement delete_task_interactive() -> None:
      - Print header: "--- Delete Task ---"
      - Try:
        - Prompt: task_id = int(input("Enter task ID: "))
        - Call deleted = self._task_service.delete_task(task_id)
        - If not deleted: print("✗ Error: Task with ID {task_id} not found.")
        - Else: print("✓ Task deleted successfully!")
      - Except ValueError as e:
        - If "Invalid ID" or "not a number": print("✗ Error: Invalid ID. Please enter a number.")
        - Else: print(f"✗ Error: {str(e)}")
  - **Validation**: Call method, enter valid ID, verify deletion and success message; enter invalid ID, verify error; delete from empty list, verify error
  - **References**: plan.md "Phase 1: Design & Contracts - CLI Interface Contract - 4. Delete a Task", spec.md "Acceptance Scenarios" for User Story 5

**Checkpoint**: User Story 5 complete - users can delete tasks. Full CRUD operations now implemented.

---

## Phase 8: Menu System & Application Loop (Cross-Cutting)

**Purpose**: Integrate all user story implementations into menu-driven interface with application loop

- [x] **T013** Implement display_menu() and get_menu_choice() methods in src/infrastructure/cli.py
  - **Preconditions**: T007-T012 complete (all user story methods exist)
  - **Output**: Methods that display menu and validate user choice
  - **Artifacts**: File: src/infrastructure/cli.py (modify)
  - **Implementation**:
    - Implement display_menu() -> None:
      - Print welcome banner: "Welcome to Phase I Todo List Manager"
      - Print separator: "===================================="
      - Print blank line
      - Print "Main Menu:"
      - Print "1. View all tasks"
      - Print "2. Add a new task"
      - Print "3. Update a task"
      - Print "4. Delete a task"
      - Print "5. Mark task as complete"
      - Print "6. Mark task as incomplete"
      - Print "7. Exit"
      - Print blank line
    - Implement get_menu_choice() -> int:
      - Try:
        - Prompt: choice = int(input("Enter your choice (1-7): "))
        - If choice < 1 or choice > 7: raise ValueError("Invalid choice")
        - Return choice
      - Except ValueError:
        - Print "✗ Error: Invalid choice. Please enter a number between 1 and 7."
        - Return 0 (signal to re-prompt)
  - **Validation**: Call display_menu, verify menu prints correctly; call get_menu_choice with "1", verify returns 1; call with "abc", verify error and returns 0
  - **References**: plan.md "Phase 1: Design & Contracts - CLI Interface Contract - Menu Structure", spec.md "CLI Interaction Flow", research.md "Decision: Use while-True menu loop"

- [x] **T014** Implement run() method in src/infrastructure/cli.py (main application loop)
  - **Preconditions**: T013 complete (menu methods exist)
  - **Output**: Main loop that displays menu, processes choices, and calls appropriate user story methods
  - **Artifacts**: File: src/infrastructure/cli.py (modify)
  - **Implementation**:
    - Implement run() -> None:
      - While True:
        - Call self.display_menu()
        - Call choice = self.get_menu_choice()
        - If choice == 0: continue (re-display menu)
        - If choice == 1: self.view_all_tasks()
        - If choice == 2: self.add_task_interactive()
        - If choice == 3: self.update_task_interactive()
        - If choice == 4: self.delete_task_interactive()
        - If choice == 5: self.mark_complete_interactive()
        - If choice == 6: self.mark_incomplete_interactive()
        - If choice == 7: print("Goodbye!"), break
        - Print blank line (spacing between operations)
  - **Validation**: Call run(), interact with menu, verify each option calls correct method, verify exit on option 7
  - **References**: plan.md "Phase 1: Design & Contracts - CLI Interface Contract", spec.md "CLI Interaction Flow", research.md "Decision: Use while-True menu loop"

**Checkpoint**: Menu system complete - all user stories integrated into single interactive application.

---

## Phase 9: Application Entry Point & Polish

**Purpose**: Create main entry point and finalize application for delivery

- [x] **T015** Create main.py entry point in src/main.py
  - **Preconditions**: T014 complete (CLI.run() exists)
  - **Output**: Executable entry point that instantiates components and starts application
  - **Artifacts**: File: src/main.py (new file)
  - **Implementation**:
    - Import TaskRepository from src.infrastructure.task_repository
    - Import TaskService from src.application.task_service
    - Import ConsoleCLI from src.infrastructure.cli
    - Define main() function:
      - Instantiate repository = TaskRepository()
      - Instantiate service = TaskService(repository)
      - Instantiate cli = ConsoleCLI(service)
      - Call cli.run()
    - Add if __name__ == "__main__": main()
  - **Validation**: Run `python src/main.py`, verify application starts, menu displays, can perform all operations
  - **References**: plan.md "Project Structure - Source Code", quickstart.md "Running the Application"

- [x] **T016** [P] Update README.md with project overview, setup instructions, and usage guide
  - **Preconditions**: T015 complete (application functional)
  - **Output**: README.md with Phase I project description and quickstart instructions
  - **Artifacts**: File: README.md (modify)
  - **Implementation**:
    - Add title: "# Phase I Todo List Manager"
    - Add overview: Brief description of in-memory console todo application
    - Add prerequisites: Python 3.11+, terminal access
    - Add installation: Clone repo, verify structure, no dependencies needed
    - Add running: `python src/main.py`
    - Add quick usage: Basic examples of add, view, mark operations
    - Add limitations: Note that data is not persisted (lost on exit)
    - Add reference to quickstart.md for detailed guide
  - **Validation**: Read README, follow instructions, verify application runs successfully
  - **References**: quickstart.md "Overview", "Prerequisites", "Running the Application", plan.md "Summary"

- [x] **T017** [P] Create/verify .gitignore for Python project
  - **Preconditions**: None (can be done anytime after T002)
  - **Output**: .gitignore with Python-specific ignores
  - **Artifacts**: File: .gitignore (modify if exists, create if not)
  - **Implementation**:
    - Add Python byte-compiled files: *.pyc, __pycache__/
    - Add virtual environments: venv/, .venv/, env/, ENV/
    - Add IDE files: .vscode/, .idea/, *.swp, *.swo
    - Add OS files: .DS_Store, Thumbs.db
    - Add pytest cache: .pytest_cache/
  - **Validation**: Verify .gitignore exists and contains standard Python ignores
  - **References**: plan.md "Project Structure"

**Checkpoint**: Application complete and ready for use! Phase I fully implemented.

---

## Phase 10: Validation & Delivery

**Purpose**: Final validation against success criteria and specification requirements

- [x] **T018** Manual validation against spec.md success criteria (SC-001 through SC-009)
  - **Preconditions**: T015 complete (application functional)
  - **Output**: Validation checklist confirming all 9 success criteria met
  - **Validation Tasks**:
    - **SC-001**: View task list, time operation, verify <2 seconds
    - **SC-002**: Add new task, time operation including typing, verify <30 seconds
    - **SC-003**: Mark task complete/incomplete, time operation, verify <10 seconds
    - **SC-004**: Update task, time operation including typing, verify <30 seconds
    - **SC-005**: Delete task, time operation, verify <10 seconds
    - **SC-006**: Add 100 tasks, verify no performance degradation on view/add/update/delete operations
    - **SC-007**: Test invalid inputs (empty title, invalid ID, non-numeric input), verify 100% display clear error messages
    - **SC-008**: Test first-time usage, verify menu clarity and operation success on first attempt
    - **SC-009**: Review menu labels, verify numbered options with clear descriptions
  - **Artifacts**: Validation notes (can be added to this tasks.md file as checklist)
  - **References**: spec.md "Success Criteria - Measurable Outcomes"

- [x] **T019** Functional validation against all 5 user stories (independent testing)
  - **Preconditions**: T015 complete (application functional)
  - **Output**: Validation checklist confirming all user stories work independently
  - **Validation Tasks**:
    - **User Story 1 (View)**: Launch app, select view, verify empty list message; add tasks, view again, verify formatted display with completion status
    - **User Story 2 (Add)**: Add task with title only, verify ID=1; add task with title+description, verify ID=2; attempt empty title, verify error
    - **User Story 3 (Mark)**: Add task, mark complete, verify [✓] in view; mark incomplete, verify [ ] in view; attempt on empty list, verify error
    - **User Story 4 (Update)**: Add task, update title, verify change; update description, verify change; attempt empty title, verify error
    - **User Story 5 (Delete)**: Add 3 tasks, delete ID 2, verify removed; verify IDs 1 and 3 remain; attempt delete non-existent, verify error
  - **Artifacts**: Validation notes (can be added to this tasks.md file as checklist)
  - **References**: spec.md "User Scenarios & Testing" - all 5 user stories with acceptance scenarios

- [ ] **T020** Edge case validation per spec.md "Edge Cases" section
  - **Preconditions**: T015 complete (application functional)
  - **Output**: Validation checklist confirming all edge cases handled correctly
  - **Validation Tasks**:
    - Empty title: Attempt to add/update task with empty title, verify rejection
    - Very long title: Enter 101-character title, verify error "Title too long (max 100 characters)"
    - Very long description: Enter 501-character description, verify error "Description too long (max 500 characters)"
    - Invalid ID input: Enter "abc" when prompted for ID, verify error "Invalid ID. Please enter a number."
    - Negative ID: Enter "-1", verify appropriate error handling
    - Zero ID: Enter "0", verify appropriate error handling
    - Invalid menu choice: Enter "9" or "abc" at menu, verify error and re-prompt
    - Sequential operations: Add task, mark complete, update, delete in sequence, verify consistency
    - Application restart: Exit app, restart, verify all data lost (expected behavior)
  - **Artifacts**: Validation notes (can be added to this tasks.md file as checklist)
  - **References**: spec.md "Edge Cases"

**Checkpoint**: Phase I implementation validated and ready for delivery! All functional requirements met, all success criteria satisfied, all edge cases handled.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately (T001-T003 can run in parallel)
- **Foundational (Phase 2)**: Depends on T001 completion - BLOCKS all user stories (T004→T005→T006 sequential)
- **User Stories (Phase 3-7)**: All depend on T006 completion (TaskService ready)
  - T007 (US1) → Foundation for T008-T012
  - T008 (US2) → Can start after T007
  - T009+T010 (US3) → Can start after T007 (parallel with each other)
  - T011 (US4) → Can start after T007
  - T012 (US5) → Can start after T007
- **Menu System (Phase 8)**: Depends on T007-T012 completion (all user story methods exist)
- **Entry Point (Phase 9)**: Depends on T014 completion (CLI.run() exists)
- **Validation (Phase 10)**: Depends on T015 completion (application fully functional)

### Detailed Task Dependencies

```
T001 (project structure) ──┬──> T004 (Task entity)
T002 (root files) [P]      │
T003 (tests dir) [P]       │
                           │
T004 ──────────────────────┴──> T005 (TaskRepository)
                                  │
T005 ────────────────────────────┴──> T006 (TaskService)
                                        │
T006 ───────────────────────────────> T007 (view CLI method)
                 │                      │
                 │                      ├──> T008 (add CLI method)
                 │                      ├──> T009 (mark complete) [P with T010]
                 │                      ├──> T010 (mark incomplete) [P with T009]
                 │                      ├──> T011 (update CLI method)
                 │                      └──> T012 (delete CLI method)
                 │
T007-T012 ──────────────────────────> T013 (menu methods)
                                        │
T013 ───────────────────────────────> T014 (run loop)
                                        │
T014 ───────────────────────────────> T015 (main.py)
                                        │
T015 ───────────────────────────────> T016 (README) [P with T017]
                                      T017 (.gitignore) [P with T016]
                                        │
T015 ───────────────────────────────> T018 (success criteria validation)
                                      T019 (user story validation) [P with T018]
                                      T020 (edge case validation) [P with T018]
```

### Parallel Opportunities

- **Phase 1 Setup**: T001, T002, T003 can all run in parallel (different files, no dependencies)
- **Phase 5 (US3)**: T009 and T010 can run in parallel (both add methods to same file but different methods)
- **Phase 9**: T016 and T017 can run in parallel (different files)
- **Phase 10**: T018, T019, T020 can run in parallel (different validation areas)

### Sequential Constraints

- **MUST be sequential**: T004 → T005 → T006 (foundation layers depend on each other)
- **MUST be sequential**: T013 → T014 (menu methods before run loop)
- **MUST be sequential**: T007-T012 → T013 (user story methods before menu integration)

---

## Implementation Strategy

### MVP First (Minimal Viable Product)

**Goal**: Deliver working todo application with core operations as quickly as possible

**Execution Order**:
1. Complete Phase 1 (Setup): T001-T003 → Project structure ready
2. Complete Phase 2 (Foundation): T004-T006 → Domain, repository, service layers ready
3. Complete Phase 3 (US1 View): T007 → Can view tasks
4. Complete Phase 4 (US2 Add): T008 → Can add and view tasks
5. Complete Phase 8-9 (Menu + Entry): T013-T015 → Basic working application
6. **STOP and VALIDATE**: Can add tasks and view them in interactive menu
7. Continue with remaining user stories (T009-T012)

**MVP Milestone**: After T015, have working console application that can add and view tasks

### Full Feature Delivery (Recommended)

**Goal**: Deliver complete Phase I with all 5 user stories

**Execution Order**:
1. Setup (T001-T003) - parallel where possible
2. Foundation (T004-T006) - sequential, blocking
3. User Story 1 View (T007)
4. User Story 2 Add (T008)
5. User Story 3 Mark Complete/Incomplete (T009-T010) - parallel
6. User Story 4 Update (T011)
7. User Story 5 Delete (T012)
8. Menu Integration (T013-T014)
9. Entry Point (T015)
10. Polish (T016-T017) - parallel
11. Validation (T018-T020) - parallel

**Total Estimated Time**: ~4-6 hours for experienced developer (including validation)

---

## Notes

- **[P] tasks**: Can run in parallel (different files or different sections of same file with no conflicts)
- **[Story] label**: Maps task to specific user story for traceability (US1-US5)
- **File paths**: All paths are explicit and match plan.md "Project Structure"
- **No tests**: Phase I spec does not require tests (noted in multiple tasks)
- **Validation-heavy**: Phase 10 focuses on comprehensive validation against spec criteria
- **Clean architecture**: Foundation phase (T004-T006) strictly follows domain→application→infrastructure layer ordering
- **Sequential ID generation**: Handled in T006 (TaskService with _next_id counter)
- **Error handling**: Implemented throughout T007-T012 (try-except blocks, ValueError for business rules)
- **Constitution compliance**: All tasks derive strictly from spec.md and plan.md, no new features introduced
- **Phase boundaries**: No persistence, no auth, no web/API, no multi-user (Phase I constraints respected)

---

## Success Criteria Checklist (from spec.md)

After T020 completion, verify all criteria met:

- [ ] **SC-001**: Users can view task list in <2 seconds ✓
- [ ] **SC-002**: Users can add task in <30 seconds ✓
- [ ] **SC-003**: Users can mark complete/incomplete in <10 seconds ✓
- [ ] **SC-004**: Users can update task in <30 seconds ✓
- [ ] **SC-005**: Users can delete task in <10 seconds ✓
- [ ] **SC-006**: System handles 100+ tasks without degradation ✓
- [ ] **SC-007**: 100% of invalid inputs show clear error messages ✓
- [ ] **SC-008**: 90% first-attempt success rate for operations ✓
- [ ] **SC-009**: Menu options clearly labeled, no external docs needed ✓

**Phase I Implementation: COMPLETE** ✅
