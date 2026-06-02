# Student PDF Report Service

A standalone Python microservice that generates PDF reports for students. It
consumes the existing Node.js backend (`GET /api/v1/students/:id`) — it never
talks to the database directly — and renders the returned JSON into a
downloadable PDF.

## Endpoints

| Method | Path | Description |
| ------ | ---- | ----------- |
| GET | `/api/v1/students/{id}/report` | Fetch the student from the backend and return a PDF (`application/pdf`, as an attachment). |
| GET | `/health` | Liveness probe. |

Error mapping: student missing → `404`, backend auth failure → `502`, backend
unreachable → `503`.

## How it works

1. Logs in to the backend as admin (`POST /api/v1/auth/login`).
2. The backend issues `accessToken` / `refreshToken` / `csrfToken` cookies with
   the `Secure` flag. A normal cookie jar will not resend `Secure` cookies over
   the plain HTTP we speak inside the Docker network, so the token values are
   read from the login response and sent back manually as a `Cookie` header plus
   the `x-csrf-token` header (`app/backend_client.py`). The backend's security is
   left untouched.
3. The student JSON is rendered to PDF with `fpdf2` (`app/pdf_generator.py`).

The admin role bypasses the backend's granular access-control check, so it can
read any student record.

## Configuration (environment variables)

| Variable | Default | Purpose |
| -------- | ------- | ------- |
| `BACKEND_URL` | `http://backend:5007/api/v1` | Backend API base URL (incl. `/api/v1`). |
| `ADMIN_USERNAME` | `admin@school-admin.com` | Backend login. |
| `ADMIN_PASSWORD` | `3OU4zn3q6Zh9` | Backend password. |
| `PORT` | `8000` | Port this service listens on. |
| `REQUEST_TIMEOUT` | `10` | Outbound HTTP timeout (seconds). |

## Running (Docker)

From the repository root:

```bash
docker compose up --build          # starts db + backend + python-service
curl -s http://localhost:8000/api/v1/students/<id>/report -o report.pdf
```

## Tests

The suite mocks the backend (via `respx`) and never hits the network, so it runs
in isolation:

```bash
docker compose run --rm python-service uv run pytest
```

Or locally with uv installed:

```bash
uv run pytest
```

## Notes / limitations

- The PDF uses core latin-1 fonts; characters outside latin-1 (e.g. CJK) are
  substituted rather than rendered. A TTF font could be bundled if full Unicode
  output is required.
