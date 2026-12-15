# Architectural Plan: Phase II - Full-Stack Web Todo Application

## 1. Layout & Isolation
- Preserve Phase I under `src/` untouched.
- Place Phase II under `phase-2/`:
  - `phase-2/backend/` — FastAPI + SQLModel application
  - `phase-2/frontend/` — Next.js App Router + TypeScript + Tailwind CSS application

## 2. Backend Architecture (`phase-2/backend/`)
Following Clean Architecture (Infrastructure -> Application -> Domain):
- `app/core/config.py`: Environment-driven settings (`DATABASE_URL` defaulting to local SQLite `sqlite:///./phase2_todo.db`, `JWT_SECRET_KEY`, `JWT_ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `CORS_ORIGINS`).
- `app/core/security.py`: Password hashing (`bcrypt` via `passlib` or direct `bcrypt` stdlib-free check) and JWT token creation/verification (`PyJWT`).
- `app/core/database.py`: SQLModel engine creation (handling SQLite `check_same_thread=False` vs PostgreSQL pooling) and session dependency.
- `app/models/entities.py`: SQLModel table models (`User`, `Task`) + Pydantic request/response schemas (`UserCreate`, `UserLogin`, `TokenResponse`, `UserRead`, `TaskCreate`, `TaskUpdate`, `TaskRead`, `TaskListResponse`).
- `app/services/auth_service.py`: User registration, credential verification, JWT issuance.
- `app/services/task_service.py`: Owner-scoped task CRUD, stats computation, bulk mark-complete, and clear-completed.
- `app/api/routes/auth.py`: `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`.
- `app/api/routes/tasks.py`: `GET /api/tasks`, `POST /api/tasks`, `PUT /api/tasks/{id}`, `PATCH /api/tasks/{id}/complete`, `PATCH /api/tasks/{id}/incomplete`, `DELETE /api/tasks/{id}`, `POST /api/tasks/mark-all-complete`, `POST /api/tasks/clear-completed`.
- `app/main.py`: FastAPI app, CORS middleware, correlation-ID logging middleware, `/health` endpoint, table creation lifespan.

## 3. Frontend Architecture (`phase-2/frontend/`)
- Next.js 14+ App Router with TypeScript and Tailwind CSS:
  - `src/lib/types.ts`: Shared TypeScript interfaces for User, Task, Stats, Filters.
  - `src/lib/api.ts`: Typed REST client attaching `Authorization: Bearer <token>` and handling `401` auto-signout.
  - `src/components/AuthPanel.tsx`: Sign In / Create Account tabs with validation & error states.
  - `src/components/TaskForm.tsx`: Create & Edit modal/form with character counters, priority, due date, category.
  - `src/components/TaskWorkspace.tsx`: Stats cards, completion bar, filters, sorting, search, bulk actions, task cards, delete modal, light/dark mode toggle.
  - `src/app/page.tsx`: Root client shell managing session hydration and routing between AuthPanel and TaskWorkspace.

## 4. Database Configuration
- When `DATABASE_URL` is provided (e.g. `postgresql+psycopg2://...` for Neon DB), SQLModel connects directly to PostgreSQL.
- When omitted, defaults to local SQLite (`phase-2/backend/phase2_todo.db`) so development and tests work out of the box without external setup.
