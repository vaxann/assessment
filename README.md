# School Management — PDF Report Microservice (Dockerized)

Everything runs in Docker containers — Postgres, the Node.js backend and the new
Python PDF service — so nothing touches the host. One command brings up the whole
stack, already seeded and testable.

```bash
cp .env.example .env      # one root file holds all configuration
docker compose up --build
```

All environment variables for every service live in a single root `.env`
(template: `.env.example`). `.env` itself is git-ignored.

| Service | URL | Notes |
| ------- | --- | ----- |
| Python PDF service | http://localhost:8000 | the deliverable |
| Node.js backend API | http://localhost:5007 | |
| PostgreSQL | localhost:5432 | auto-seeded on first start |
| Frontend (optional) | http://localhost:5173 | only with `--profile frontend` |

## What was built

### 1. Python PDF report microservice (`python-service/`)
A standalone FastAPI service that generates a PDF report for a student by
consuming the Node.js API — it never touches the database.

```
GET http://localhost:8000/api/v1/students/{id}/report   ->  application/pdf
GET http://localhost:8000/health
```

It logs into the backend as admin, fetches `GET /api/v1/students/{id}`, and
renders the JSON to PDF with `fpdf2`. Auth detail and design notes are in
[`python-service/README.md`](python-service/README.md). Stack: FastAPI · httpx ·
fpdf2, managed with **uv**.

```bash
# generate a report (student id 2 is seeded by default)
curl -s http://localhost:8000/api/v1/students/2/report -o report.pdf
```

A pre-generated example report, **`student_report.pdf`**, is included in the
repository root so you can see the output without running anything.

### 2. Student CRUD (the "missing CRUD" issue)
The backend's student controllers shipped as empty stubs (`//write your code`),
so `GET /students/:id` returned nothing — leaving the Python service with no data
to consume. All five handlers are now wired to the (already-implemented) service
layer, plus a `DELETE` route was added:

| Method | Path | Behaviour |
| ------ | ---- | --------- |
| GET | `/api/v1/students` | list |
| GET | `/api/v1/students/:id` | detail |
| POST | `/api/v1/students` | create |
| PUT | `/api/v1/students/:id` | update |
| POST | `/api/v1/students/:id/status` | enable/disable |
| DELETE | `/api/v1/students/:id` | **soft-delete** (`is_active=false`) |

`DELETE` is a soft-delete because `users` is referenced by other tables without
`ON DELETE CASCADE`, so a hard delete would fail on foreign-key constraints.

## Running the tests

The Python unit tests mock the backend (`respx`) and never hit the network:

```bash
docker compose run --rm python-service uv run pytest
# 18 passed — coverage ~96%
```

## Manual API check (CRUD with auth)

Auth is cookie-based JWT + a CSRF header. Demo admin:
`admin@school-admin.com` / `3OU4zn3q6Zh9`.

```bash
# login, store cookies
curl -s -c jar.txt -X POST http://localhost:5007/api/v1/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"admin@school-admin.com","password":"3OU4zn3q6Zh9"}' >/dev/null
CSRF=$(awk '/csrfToken/{print $7}' jar.txt | tail -1)

# call a protected endpoint (cookies + x-csrf-token header)
curl -s -b jar.txt -H "x-csrf-token: $CSRF" http://localhost:5007/api/v1/students/2
```

## Notes

- **Single root `.env`**: configuration for all services was consolidated into
  one root `.env` (the old per-app `backend/.env` and `frontend/.env` were
  removed). The backend reads it via `env_file`; the Python service receives only
  the few vars it needs (no DB credentials), keeping it isolated.
- **Port drift fixed**: the backend listens on `5007`, but the old `.env`/frontend
  pointed at `5000`. The root `.env` now uses consistent values.
- **Seed had no students**: the base seed only ships the admin account (and no
  classes/sections, which students require via FK). `seed_db/seed-sample-data.sql`
  adds one class, section and sample student so the endpoints work out of the box.
  It is idempotent and loaded last.
- **Secure cookies over HTTP**: the backend issues `Secure` cookies; a normal
  cookie jar won't resend them over the plain HTTP used inside the Docker network.
  The Python client reads the token values from the login response and sends them
  back as manual headers — the backend's auth is left untouched.
- **Security**: a code/dependency review found no malware or hidden instructions.
  The demo secrets in `.env.example` are weak and the npm dependencies carry known
  CVEs (incl. the deprecated `request`); both are out of scope here but isolated
  inside containers.

Tear everything down (and wipe the seeded data) with:

```bash
docker compose down -v
```
