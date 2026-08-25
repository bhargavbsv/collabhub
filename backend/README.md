# CollabHub Backend

Django REST API with JWT authentication, collaborative workspaces, and real-time updates.

## Prerequisites

- Python 3.11+
- PostgreSQL 14+
- Redis 7+ (required for Channels and Celery in development)

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # macOS/Linux
pip install -r requirements.txt
cp ../.env.example ../.env
python manage.py migrate
```

## Local Development (3 processes)

**1. Django (HTTP + WebSocket via ASGI)**

```bash
python manage.py runserver
```

For WebSocket support in production-like dev, use Daphne:

```bash
daphne -b 0.0.0.0 -p 8000 config.asgi:application
```

**2. Redis**

Start your local Redis service (must match `REDIS_URL` in `.env`).

**3. Celery worker**

```bash
celery -A config worker -l info
```

## API Documentation

- Swagger UI: http://localhost:8000/api/docs/
- ReDoc: http://localhost:8000/api/redoc/

## WebSocket

Connect with JWT access token:

```text
ws://localhost:8000/ws/workspaces/{workspace_id}/?token=<access_token>
```

## Testing

```bash
pytest
```

Tests use in-memory channel layer and eager Celery (no Redis worker required for tests).

Optional PostgreSQL compatibility verification:

```bash
set POSTGRES_TEST=1
set DJANGO_SETTINGS_MODULE=config.settings.postgres_test
pytest tests/test_postgresql_compat.py -v
```

## Production Settings

Use `DJANGO_SETTINGS_MODULE=config.settings.production` with:

- `DJANGO_SECRET_KEY` (required)
- `DJANGO_ALLOWED_HOSTS` (required)
- `CORS_ALLOWED_ORIGINS`
- Optional: `DJANGO_SECURE_SSL_REDIRECT`, `DB_SSLMODE`, `DB_CONN_MAX_AGE`

Run Celery Beat for scheduled notification cleanup:

```bash
celery -A config beat -l info
```
