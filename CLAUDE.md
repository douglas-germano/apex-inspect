# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

### Docker (full stack)
```bash
docker compose up --build
```

### Backend (local)
```bash
cd backend
source .venv/bin/activate          # venv is at backend/.venv
uvicorn app.main:app --reload       # http://localhost:8000
alembic upgrade head                # run migrations
python -m app.db.seed               # seed initial data (admin user)
```

### Frontend (local)
```bash
cd frontend
npm run dev     # http://localhost:3000
npm run build
npm run lint
```

## Architecture

### Backend — FastAPI + SQLAlchemy

`backend/app/` layers:

- **`api/`** — Route handlers, one file per domain (`companies`, `equipment`, `inspections`, `checklists`, `reports`, `users`, `auth`, `dashboard`). All routes live under `/api/v1`.
- **`models/`** — SQLAlchemy ORM models. `enums.py` defines `UserRole` (`admin`, `engenheiro`, `tecnico`, `cliente`).
- **`schemas/`** — Pydantic request/response schemas, mirroring the models directory.
- **`services/`** — Business logic (`inspection_service`, `report_service`, `equipment_service`, `storage_service`). PDF generation via WeasyPrint uses `templates/report.html` through Jinja2.
- **`repositories/base.py`** — Generic CRUD base repository used across domains.
- **`core/deps.py`** — FastAPI dependency injection: `get_current_user`, `require_roles(*roles)`, `ensure_company_scope`, `can_write`. Auth uses JWT via `python-jose`.
- **`db/seed.py`** — Creates the initial admin user (`admin@apexengenharia.com.br` / `admin123`).

Database migrations are managed with Alembic (`backend/alembic/`).

### Frontend — Next.js 16 + TypeScript

- **`app/`** — Next.js App Router pages: `dashboard`, `empresas`, `equipamentos`, `inspecoes`, `laudos`, `usuarios`, `portal-cliente`, `login`.
- **`components/`** — Shared UI: `AppShell` (layout/nav), `EntityModal`/`EntityForm` (generic CRUD dialogs), `ConfirmModal`, `RequireAuth` (auth guard), `MetricCard`, `Badge`.
- **`lib/api.ts`** — Typed `api<T>()` fetch wrapper. Token stored in `localStorage` under `apex_token`. `NEXT_PUBLIC_API_URL` env var controls backend URL (defaults to `http://localhost:8000`).
- **`lib/types.ts`** — Shared TypeScript interfaces matching backend Pydantic schemas.

### Auth Flow

Backend issues JWT on `POST /api/v1/auth/login`. Frontend stores token in `localStorage` and injects it as `Authorization: Bearer` on every request via `lib/api.ts`. `RequireAuth` component guards protected pages client-side; `require_roles()` dependency enforces role-based access server-side.

### PDF Reports

`report_service.py` renders `templates/report.html` via Jinja2 + WeasyPrint to produce PDFs. Files are written to `backend/app/uploads/` and served via `GET /api/v1/reports/{id}/download`.

## Environment

Backend config is driven by `backend/.env` (see `backend/.env.example`). Key vars: `DATABASE_URL`, `SECRET_KEY`, `ACCESS_TOKEN_EXPIRE_MINUTES`.

Frontend env: `NEXT_PUBLIC_API_URL` (defaults to `http://localhost:8000`).
