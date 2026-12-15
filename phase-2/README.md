# Phase II: Full-Stack Web Todo Application

Phase II provides a multi-user, production-ready full-stack web application while preserving Phase I under `src/`.

## Architecture & Production Features

- **Backend (`phase-2/backend/`)**: FastAPI + SQLModel + PyJWT + bcrypt
  - PostgreSQL / Neon DB via `DATABASE_URL`, with automatic local SQLite fallback for local development
  - Production startup guard (`ENVIRONMENT=production` requires a `>= 32` char non-default `JWT_SECRET_KEY`)
  - Sliding-window rate limiting on `/api/auth/login` and `/api/auth/register` (`429` + `Retry-After`)
  - Security headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`)
  - Structured JSON stdout logging with `X-Request-ID` correlation IDs
  - Liveness (`GET /health`) and database readiness (`GET /ready`) probes
- **Frontend (`phase-2/frontend/`)**: Next.js 15 + React 19 + TypeScript + Tailwind CSS
  - Standalone output mode (`output: "standalone"`) for minimal Docker images
  - Custom `error.tsx` error boundary and `not-found.tsx`
  - Security headers configured in `next.config.mjs`

## Option A: Run with Docker Compose (Recommended for Production)

1. Copy `phase-2/.env.example` to `phase-2/.env` and set strong values for `POSTGRES_PASSWORD` and `JWT_SECRET_KEY` (at least 32 characters).
2. Start the full PostgreSQL + FastAPI + Next.js stack:

```powershell
cd f:\Todo_List\Hackathon-Todo-List\phase-2
docker compose up --build -d
```

- Frontend: `http://localhost:3000`
- Backend readiness probe: `http://localhost:8000/ready`

## Option B: Run Locally Without Docker

### 1. Backend (Port 8000)

```powershell
cd f:\Todo_List\Hackathon-Todo-List\phase-2\backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

To connect **Neon DB / PostgreSQL**, copy `phase-2/backend/.env.example` to `phase-2/backend/.env` and set `DATABASE_URL` and `JWT_SECRET_KEY`.

### 2. Frontend (Port 3000)

```powershell
cd f:\Todo_List\Hackathon-Todo-List\phase-2\frontend
npm install
npm run build
npm run start
```
