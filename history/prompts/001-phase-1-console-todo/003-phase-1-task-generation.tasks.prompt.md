---
id: 003
title: Phase 1 Task Generation
stage: tasks
date: 2026-01-02
surface: agent
model: claude-sonnet-4-5-20250929
feature: 001-phase-1-console-todo
branch: 001-phase-1-console-todo
user: system
command: /sp.tasks
labels: ["tasks", "phase-1", "implementation-tasks", "atomic-tasks", "clean-architecture"]
links:
  spec: specs/001-phase-1-console-todo/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/001-phase-1-console-todo/tasks.md
tests:
 - N/A (task generation phase, no code written)
---

## Prompt

Break the Phase I technical plan into atomic implementation tasks.

Each task must include:
- Task ID
- Clear description
- Preconditions
- Expected output
- Artifacts to be created or modified
- Explicit references to the Phase I specification and plan sections

Tasks must cover:
1. Task data model and in-memory storage
2. CLI menu and application loop
3. Add task functionality
4. View task list functionality
5. Update task functionality
6. Delete task functionality
7. Mark task complete/incomplete
8. Input validation and error handling
9. Application startup and exit flow

Rules:
- Tasks must be small, testable, and sequential
- Do NOT introduce new features
- Do NOT include future phases
- Tasks must be sufficient to fully implement Phase I

## Response snapshot

Created comprehensive task breakdown with 20 atomic implementation tasks organized into 10 phases.

**Task Organization**:

**Phase 1: Setup (T001-T003)** - Project structure initialization
- T001: Create src/ layer directories (domain, application, infrastructure)
- T002 [P]: Create root files (README, requirements.txt, .gitignore)
- T003 [P]: Create tests/ directory (empty placeholder)

**Phase 2: Foundational (T004-T006)** - Core layers (BLOCKS all user stories)
- T004: Task entity (dataclass in src/domain/task.py)
- T005: TaskRepository (in-memory dict storage in src/infrastructure/task_repository.py)
- T006: TaskService (7 business methods + ID counter in src/application/task_service.py)

**Phase 3-7: User Stories (T007-T012)** - Feature implementation
- T007 [US1]: view_all_tasks() in CLI (formatted display, empty state)
- T008 [US2]: add_task_interactive() in CLI (prompt title/description, call service)
- T009 [P] [US3]: mark_complete_interactive() in CLI
- T010 [P] [US3]: mark_incomplete_interactive() in CLI
- T011 [US4]: update_task_interactive() in CLI (prompt ID, optional title/description)
- T012 [US5]: delete_task_interactive() in CLI (prompt ID, confirm deletion)

**Phase 8: Menu System (T013-T014)** - Integration layer
- T013: display_menu() and get_menu_choice() methods (menu display + validation)
- T014: run() method (main application loop, while-True with menu dispatch)

**Phase 9: Entry Point & Polish (T015-T017)** - Delivery preparation
- T015: main.py entry point (instantiate components, start app)
- T016 [P]: README.md (overview, setup, usage)
- T017 [P]: .gitignore (Python-specific ignores)

**Phase 10: Validation (T018-T020)** - Quality assurance
- T018: Manual validation against 9 success criteria (SC-001 through SC-009)
- T019: Functional validation against 5 user stories (independent testing)
- T020: Edge case validation (empty title, long inputs, invalid IDs, etc.)

**Task Characteristics**:

**Atomic & Testable**: Each task produces single, verifiable artifact
- T004: Task dataclass → Can instantiate Task(id=1, title="Test", ...)
- T007: view_all_tasks() → Can call method, verify output format
- T015: main.py → Can run `python src/main.py`, app starts

**Detailed Specifications**: Every task includes:
- Preconditions (what must be complete first)
- Output (what the task produces)
- Artifacts (files created/modified with exact paths)
- Implementation details (step-by-step instructions)
- Validation criteria (how to verify completion)
- References (spec.md, plan.md, research.md, data-model.md sections)

**Example - T006 (TaskService)**:
- Preconditions: T004 (Task entity), T005 (TaskRepository)
- Output: TaskService with 7 methods and sequential ID generation
- Artifacts: src/application/task_service.py
- Implementation: 15 detailed steps including:
  - Initialize with repository and _next_id = 1
  - add_task: Validate title (empty, >100 chars), description (>500 chars), create Task, increment ID, save, return
  - update_task: Get existing, validate, update fields, save, return
  - delete_task: Check empty list, call repository.delete
  - mark_task_complete/incomplete: Check empty list, get task, set completed, save, return
- Validation: Can add task with ID=1, second task gets ID=2, business rules enforced
- References: plan.md "Application Layer", research.md "ID counter", "Validation strategy"

**Dependency Graph**: Clear sequential and parallel paths
- **Sequential**: T001 → T004 → T005 → T006 (foundation layers)
- **Sequential**: T007-T012 → T013 → T014 → T015 (feature → menu → entry)
- **Parallel**: T001, T002, T003 (setup)
- **Parallel**: T009, T010 (mark complete/incomplete methods)
- **Parallel**: T016, T017 (documentation polish)
- **Parallel**: T018, T019, T020 (validation categories)

**Implementation Strategies**:

**MVP First** (quickest path to working app):
1. Setup (T001-T003)
2. Foundation (T004-T006)
3. View (T007) + Add (T008)
4. Menu (T013-T014) + Entry (T015)
5. Result: Can add and view tasks in interactive menu

**Full Feature Delivery** (recommended):
1. Setup → Foundation → All 5 user stories → Menu → Entry → Polish → Validation
2. Estimated: 4-6 hours for experienced developer

**Constitution Compliance**:
- ✅ All tasks derive from spec.md (no new features)
- ✅ All tasks reference plan.md sections (technical approach documented)
- ✅ Phase I boundaries respected (no persistence, auth, web/API, multi-user)
- ✅ Clean architecture enforced (T004→T005→T006 layer ordering)
- ✅ Technology stack compliant (Python standard library only, no external deps)

**Validation Framework** (Phase 10):
- **T018**: Success criteria validation (9 criteria from spec.md)
  - SC-001: View <2s, SC-002: Add <30s, SC-003: Mark <10s
  - SC-006: Handle 100+ tasks, SC-007: 100% clear errors
  - SC-008: 90% first-attempt success
- **T019**: User story validation (5 stories independently testable)
  - US1: View empty list, view populated list
  - US2: Add with/without description, reject empty title
  - US3: Mark complete/incomplete, toggle status
  - US4: Update title, description, reject empty title
  - US5: Delete task, verify removed from list
- **T020**: Edge case validation (7 scenarios from spec.md)
  - Empty title, long title (101 chars), long description (501 chars)
  - Invalid ID (non-numeric, negative, zero, non-existent)
  - Invalid menu choice, sequential operations, data loss on restart

**Task Format Consistency**: Every task follows structure:
```
- [ ] **T###** [P?] [US#?] {Description}
  - **Preconditions**: {What must be complete}
  - **Output**: {What task produces}
  - **Artifacts**: {Files created/modified}
  - **Implementation**: {Step-by-step details}
  - **Validation**: {How to verify}
  - **References**: {Spec/plan sections}
```

**File Path Clarity**: All artifacts use exact paths from plan.md:
- Domain: src/domain/task.py
- Application: src/application/task_service.py
- Infrastructure: src/infrastructure/task_repository.py, src/infrastructure/cli.py
- Entry: src/main.py
- Root: README.md, requirements.txt, .gitignore

**No Feature Invention**: Every task implements exactly what spec.md requires
- No additional validation beyond spec (e.g., no email format validation)
- No additional features beyond 5 user stories (e.g., no search, no categories)
- No future-phase features (e.g., no persistence, no auth)

## Outcome

- ✅ Impact: 20 atomic implementation tasks ready for execution; complete blueprint from empty directory to working Phase I application
- 🧪 Tests: N/A (task generation phase, no code written; spec notes tests not required for Phase I)
- 📁 Files: Created tasks.md (850+ lines with detailed task specifications, dependency graph, validation framework)
- 🔁 Next prompts: `/sp.implement` to execute tasks sequentially, or manually implement following task order T001→T020
- 🧠 Reflection: Task breakdown successfully balances atomicity (each task independently completable) with clarity (detailed implementation steps prevent ambiguity). Foundation phase (T004-T006) correctly enforces clean architecture layer ordering. User story tasks (T007-T012) map 1:1 to CLI methods, enabling independent testing. Menu integration (T013-T014) deferred until all features ready. Validation phase (T018-T020) comprehensive, covering success criteria, user stories, and edge cases. Dependency graph enables parallel execution where possible (setup, US3 methods, polish, validation). MVP strategy allows early validation of core functionality. Estimated 4-6 hours aligns with spec complexity (~260 LOC estimate from plan.md). No ambiguity detected - each task has concrete output and validation criteria.

## Evaluation notes (flywheel)

- Failure modes observed: None - all 20 tasks generated without ambiguity or missing information
- Graders run and results (PASS/FAIL): Task Completeness: PASS (covers all 9 required areas from prompt); Task Atomicity: PASS (each task single-purpose, independently verifiable); Dependency Correctness: PASS (no circular dependencies, foundation blocks user stories correctly); Spec Adherence: PASS (no new features, all tasks derive from spec.md); Constitution Compliance: PASS (clean architecture enforced, Phase I boundaries respected, no external deps); Validation Coverage: PASS (success criteria + user stories + edge cases all tested)
- Prompt variant (if applicable): N/A (initial task generation)
- Next experiment (smallest change to try): Execute T001-T006 (foundation phase), validate that domain/application/infrastructure layers work independently before proceeding to user story implementation (validates clean architecture boundaries are testable)
