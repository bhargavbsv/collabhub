# CollabHub

A real-time collaborative workspace for teams to manage projects, tasks, discussions, and team activity.

## Documentation

- [Master Specification](docs/MASTER_SPECIFICATION.md) — product requirements
- [Software Design](docs/software_design.md) — architecture and implementation decisions
- [Backend README](backend/README.md) — API, Redis, Celery, WebSockets
- [Frontend README](frontend/README.md) — React app setup and architecture

## Technology Stack

| Layer | Technology |
|-------|------------|
| Backend | Django 5, DRF, PostgreSQL |
| Auth | JWT (SimpleJWT) with refresh rotation + blacklist |
| Real-time | Django Channels, Redis |
| Background | Celery + Redis |
| Frontend | React 19, TypeScript, Vite, Tailwind CSS, Zustand, Axios |
| Testing | pytest (backend), Vitest (frontend) |

## Prerequisites

- Python 3.11+
- Node.js 20+
- PostgreSQL 14+
- Redis 7+

## Quick Start

### 1. Environment

```bash
cp .env.example .env
# Edit .env with PostgreSQL and Redis credentials
```

### 2. Backend

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
```

Start three processes for full functionality:

```bash
# Terminal 1 — Django (HTTP + WebSocket)
python manage.py runserver

# Terminal 2 — Redis (must be running)
# Terminal 3 — Celery worker
celery -A config worker -l info

# Optional — Celery Beat (notification cleanup)
celery -A config beat -l info
```

API documentation: http://localhost:8000/api/docs/

WebSocket endpoint:

```text
ws://localhost:8000/ws/workspaces/{workspace_id}/?token=<access_token>
```

### 3. Frontend

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

App: http://localhost:5173

## Testing

### Backend

```bash
cd backend
pytest
python manage.py check
python manage.py spectacular --validate
```

Optional PostgreSQL compatibility checks (requires running PostgreSQL):

```bash
set POSTGRES_TEST=1
set DJANGO_SETTINGS_MODULE=config.settings.postgres_test
pytest tests/test_postgresql_compat.py -v
```

### Frontend

```bash
cd frontend
npm run test
npm run lint
npm run build
```

## Project Structure

```text
CollabHub/
├── backend/          # Django REST API + Channels + Celery
├── frontend/         # React + TypeScript SPA
├── docs/             # Specifications and design docs
├── .github/          # CI workflows
└── .env.example      # Environment template
```

## Production Notes

- Use `DJANGO_SETTINGS_MODULE=config.settings.production`
- Set `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, and `CORS_ALLOWED_ORIGINS`
- Run with Daphne or another ASGI server for WebSocket support
- Redis and Celery worker are required for notifications
- This repository does not include a deployment pipeline or hosting configuration

## Project Phases

| Phase | Scope | Status |
|-------|-------|--------|
| 1 | Authentication | Complete |
| 2 | Workspaces, RBAC, Projects, Tasks, Comments | Complete |
| 3 | Activity, Notifications, Redis, Celery, WebSockets | Complete |
| 4 | React + TypeScript frontend | Complete |
| 5 | Hardening, CI, documentation | Complete |
