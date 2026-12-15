# Feature Specification: Phase II - Full-Stack Web Todo Application

**Feature Branch**: `002-phase-2-fullstack-web`
**Created**: 2026-12-16
**Status**: Approved
**Input**: User request to implement Phase II (Next.js + FastAPI + SQLModel + Auth + Task Ownership + Database Persistence) while preserving Phase I in `src/`.

## Constitution Compliance Check

**Phase**: Phase II - Frontend + Enhanced Backend
**Complies with**: Constitution v2.0.0

**Phase Boundary Verification**:
- In scope: Next.js TypeScript Tailwind frontend, FastAPI REST API, SQLModel persistence (PostgreSQL/Neon DB via `DATABASE_URL` with local SQLite fallback), JWT user authentication, per-user task ownership, priorities, due dates, categories, bulk actions.
- Out of scope (Phases III-V): Autonomous AI agents, MCP servers, Docker/Kubernetes orchestration, Kafka event streaming, Dapr distributed runtime.

**Technology Compliance**:
- Backend: Python 3.11+, FastAPI, SQLModel, Pydantic, PostgreSQL (Neon DB) / SQLite fallback
- Frontend: Next.js 14+, React 18+, TypeScript, Tailwind CSS

## User Scenarios & Testing

### User Story 1 - User Registration & Authentication (P1)
As a user, I want to register an account and sign in with email and password so my tasks remain private and accessible across sessions.

**Acceptance Scenarios**:
1. Registering with a unique email, display name, and password (`>= 6` chars) creates an account and returns a JWT access token.
2. Duplicate email registration returns `409 Conflict`.
3. Logging in with valid credentials returns a JWT access token; invalid credentials return `401 Unauthorized`.
4. Unauthenticated requests to `/api/tasks*` return `401 Unauthorized`.

### User Story 2 - User-Scoped Task CRUD (P1)
As an authenticated user, I want to create, view, update, complete, and delete my own tasks with strict ownership isolation.

**Acceptance Scenarios**:
1. Created tasks store `owner_id` matching the authenticated user, plus `title` (1-100 chars), `description` (0-500 chars), `priority` (`low|medium|high`), `due_date`, `category`, and `completed`.
2. `GET /api/tasks` returns only tasks owned by the authenticated user along with stats (`total`, `completed`, `incomplete`, `overdue`).
3. Accessing, updating, toggling, or deleting another user's task ID returns `404 Not Found` (preventing information leakage).

### User Story 3 - Productivity Filtering, Sorting & Bulk Actions (P2)
As a user, I want to filter, search, sort, mark all complete, and clear completed tasks from a responsive Next.js dashboard.

**Acceptance Scenarios**:
1. Users can filter by completion status (`all`, `active`, `completed`), priority (`high`, `medium`, `low`), and search query (`title`, `description`, `category`, `#id`).
2. Users can mark all pending tasks complete or clear all completed tasks in one action.

### User Story 4 - Health & Observability (P2)
As an operator, I want a `/health` endpoint and structured request logging with correlation IDs (`X-Request-ID`).

## Success Criteria
- All FastAPI integration tests pass (`pytest`).
- Next.js production build (`npm run build`) and TypeScript check succeed with zero errors.
- Phase I CLI & Web UI tests (`test_validation.py`, `test_web_ui.py`) remain intact and passing.
