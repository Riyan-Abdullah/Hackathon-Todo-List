# Implementation Tasks: Phase II - Full-Stack Web Todo Application

- [x] **T1**: Create Phase II specification, plan, and task checklist under `specs/002-phase-2-fullstack-web/`.
- [x] **T2**: Scaffold `phase-2/backend/` configuration, database engine (PostgreSQL/Neon DB + SQLite fallback), and security utilities (bcrypt + JWT).
- [x] **T3**: Implement SQLModel `User` and `Task` entities, Pydantic schemas, `AuthService`, and owner-scoped `TaskService`.
- [x] **T4**: Implement FastAPI routes (`/health`, `/api/auth/*`, `/api/tasks/*`), CORS, and correlation-ID JSON logging.
- [x] **T5**: Write backend integration tests (`phase-2/backend/tests/test_api.py`) covering auth, ownership isolation, validation, and CRUD.
- [x] **T6**: Scaffold `phase-2/frontend/` Next.js + TypeScript + Tailwind CSS project with `.env.local.example` / `next.config.mjs` setup.
- [x] **T7**: Implement typed API client, Auth screen (Register/Login), Task Workspace (Stats, CRUD, Priorities, Due Dates, Categories, Filters, Sort, Bulk actions, Theme toggle).
- [x] **T8**: Run backend `pytest`, frontend `npm run build`, and start live Phase II backend + frontend servers.
