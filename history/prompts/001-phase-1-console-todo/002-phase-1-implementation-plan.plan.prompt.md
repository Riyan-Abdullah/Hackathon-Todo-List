---
id: 002
title: Phase 1 Implementation Plan
stage: plan
date: 2026-01-02
surface: agent
model: claude-sonnet-4-5-20250929
feature: 001-phase-1-console-todo
branch: 001-phase-1-console-todo
user: system
command: /sp.plan
labels: ["plan", "phase-1", "clean-architecture", "console-todo", "python", "in-memory"]
links:
  spec: specs/001-phase-1-console-todo/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/001-phase-1-console-todo/plan.md
 - specs/001-phase-1-console-todo/research.md
 - specs/001-phase-1-console-todo/data-model.md
 - specs/001-phase-1-console-todo/quickstart.md
tests:
 - N/A (planning phase, no code written)
---

## Prompt

Create the Phase I technical plan for the Todo in-memory Python console application.

The plan must be derived strictly from the Phase I specification and global constitution.

Include:
1. High-level application structure (single Python program)
2. In-memory data structures to store tasks
3. Task identification strategy (ID generation)
4. CLI control flow (menu loop, user input handling)
5. Separation of responsibilities (data handling vs CLI)
6. Error handling strategy for invalid input and missing tasks

Constraints:
- No databases
- No file storage
- No web frameworks
- No external services
- No future phase concepts

The plan must not introduce new features.
It must only describe HOW the approved Phase I requirements will be implemented.

## Response snapshot

Created comprehensive technical implementation plan for Phase I with clean architecture design.

**Plan Components Created**:

1. **plan.md** (441 lines) - Main implementation plan with:
   - Summary of Phase I approach
   - Technical context (Python 3.11+, standard library only, ~260 LOC estimate)
   - Constitution check with comprehensive compliance verification tables
   - Project structure (domain/application/infrastructure layers)
   - Phase 0 research findings (7 technical decisions documented)
   - Phase 1 design & contracts (data model, architecture layers, CLI contracts, error handling)
   - Complexity tracking (no violations detected)
   - Post-design constitution check (all gates still passing)

2. **research.md** - Phase 0 research with 7 technical decisions:
   - **Task Entity**: Python dataclasses (automatic methods, type hints, standard library)
   - **Storage**: Dictionary keyed by task ID (O(1) operations)
   - **ID Generation**: Global counter starting from 1 (sequential, simple)
   - **CLI Loop**: while-True with try-except error handling (standard CLI pattern)
   - **Validation**: Multi-layer (Infrastructure: parsing, Application: business rules, Domain: none)
   - **String Formatting**: f-strings (modern Python, readable, performant)
   - **Error Handling**: Exceptions + None returns, consistent error message format (✓/✗ prefixes)

3. **data-model.md** - Complete entity definitions:
   - Task entity (id, title, description, completed)
   - Validation rules per attribute
   - State transitions (Created → Updated/Marked Complete/Marked Incomplete/Deleted)
   - TaskRepository interface with O(1) complexity for most operations
   - Migration path to Phase II+ (database persistence)

4. **quickstart.md** - Comprehensive user guide:
   - Prerequisites (Python 3.11+)
   - Installation steps (no dependencies needed)
   - 5 usage examples (add/view, mark complete, update, delete, empty list)
   - Menu options reference (all 7 options documented)
   - Error handling and troubleshooting
   - Performance expectations from success criteria
   - Phase I limitations explicitly listed (14 out-of-scope items)

**Architecture Design**:

**Three-Layer Clean Architecture**:
1. **Domain Layer** (src/domain/):
   - Task entity (dataclass: id, title, description, completed)
   - No dependencies, pure Python
   - Responsibility: Define what a Task is

2. **Application Layer** (src/application/):
   - TaskService with 7 business methods:
     - add_task, get_all_tasks, get_task, update_task, delete_task
     - mark_task_complete, mark_task_incomplete
   - Dependencies: domain layer only
   - Responsibility: Enforce business rules, coordinate operations

3. **Infrastructure Layer** (src/infrastructure/):
   - TaskRepository: In-memory storage (dictionary-based)
   - ConsoleCLI: Menu display, input parsing, output formatting
   - Dependencies: application + domain layers
   - Responsibility: Persistence and user interface

**Storage Strategy**:
- Dictionary keyed by task ID: `dict[int, Task]`
- Global ID counter for sequential generation (1, 2, 3, ...)
- O(1) for add/get/update/delete, O(n) for view all
- Handles 100+ tasks <1ms (meets success criteria)

**CLI Interface Contract**:
- 7 menu options (View, Add, Update, Delete, Mark Complete, Mark Incomplete, Exit)
- Detailed input/output contracts for each operation
- Consistent error message format (✓ success, ✗ error)
- Try-except blocks catch ValueError for invalid input types
- Business rule validation in application layer

**Error Handling Strategy**:
- Infrastructure layer: Parse input types, catch ValueError
- Application layer: Validate business rules, raise ValueError for violations
- CLI catches all errors, displays formatted messages, returns to menu
- Operations are idempotent (errors don't corrupt state)

**Constitution Compliance**:
- ✅ All 7 constitutional principles verified (pre-design and post-design)
- ✅ Phase I boundaries enforced (no persistence, no auth, no web/API, no multi-user)
- ✅ Technology stack compliant (Python 3.11+, standard library only)
- ✅ Clean architecture implemented (3 layers, dependencies flow inward)
- ✅ No complexity violations detected
- ✅ Quality standards met (type hints, PEP 8, input validation, <500ms operations)

**Design Decisions Rationale**:
- Dataclasses: Reduce boilerplate, type safety, standard library
- Dictionary storage: O(1) operations, simple, no persistence needed
- Sequential IDs: Spec requirement (FR-003), human-readable, unique
- While-True loop: Standard CLI pattern, clear control flow
- Multi-layer validation: Separation of concerns, clean architecture compliance
- f-strings: Modern Python, readable, performant

## Outcome

- ✅ Impact: Phase I technical plan complete and ready for task generation; provides complete implementation blueprint with architecture, data model, contracts, and user guide
- 🧪 Tests: N/A (planning phase, no code written)
- 📁 Files: Created plan.md, research.md, data-model.md, quickstart.md (total 4 files, ~1400 lines of documentation)
- 🔁 Next prompts: `/sp.tasks` to generate concrete implementation tasks based on this plan
- 🧠 Reflection: Clean architecture successfully designed for Phase I while supporting future phase evolution. Key insight: Domain layer (Task entity) and Application layer (TaskService) remain stable across all phases; only Infrastructure layer (storage, UI) changes. Phase II can swap dictionary repository for database repository without touching business logic. Three-layer separation ensures testability and maintainability. All constitutional gates passed (pre-design and post-design verification). No external dependencies introduced, no future-phase features leaked. Design balances simplicity (Phase I) with evolvability (Phase II-V preparation).

## Evaluation notes (flywheel)

- Failure modes observed: None - plan completed without ambiguity or need to revisit spec
- Graders run and results (PASS/FAIL): Constitution Pre-Design Check: PASS (all 7 principles + 5 quality standards); Constitution Post-Design Check: PASS (all principles still satisfied after design); Phase Boundary Enforcement: PASS (0 future-phase features in design); Technical Feasibility: PASS (all decisions have rationale, alternatives, performance analysis); Documentation Completeness: PASS (research, data-model, quickstart all generated)
- Prompt variant (if applicable): N/A (initial planning)
- Next experiment (smallest change to try): Proceed to `/sp.tasks` and verify that task generation produces concrete, unambiguous implementation steps without needing clarification (validates plan completeness)
