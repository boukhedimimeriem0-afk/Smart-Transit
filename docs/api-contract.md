# API Contract – Booking Service and Validation Service

Owner: Student 1 (Adel). This file completes section 5 of `docs/contract.md`.
Any change to a path, field or status code must be announced to the team before it is merged.

## Common rules

- Format: JSON (`Content-Type: application/json`), except the QR image (PNG).
- IDs: `booking_id` is an integer, `ticket_id` is a UUID string.
- The QR code contains only the `ticket_id` text. Scanning it gives the value to send to `POST /validate`.
- Every service exposes `GET /health` (liveness: the process answers, no database call) and `GET /ready` (readiness: the database answers). Use `/health` for Kubernetes `livenessProbe` and `/ready` for `readinessProbe`.
- If the database is unreachable, any endpoint that needs it answers `503 {"detail": "Database unavailable"}` and recovers by itself when the database is back.
- Interactive documentation (Swagger): `http://<host>:<port>/docs`.

## Booking Service – port 8000

| Method | Path | Purpose | Success | Errors |
|---|---|---|---|---|
| POST | `/bookings` | Create a booking and its ticket | 201 | 422 invalid body |
| GET | `/bookings/{booking_id}` | Read one booking with its ticket | 200 | 404 unknown booking |
| GET | `/tickets/{ticket_id}` | Read ticket status (used by the Validation Service) | 200 | 404 unknown ticket |
| GET | `/tickets/{ticket_id}/qr` | QR code image of the ticket | 200 `image/png` | 404 unknown ticket |
| GET | `/health` | Liveness check | 200 | – |
| GET | `/ready` | Readiness check (database reachable) | 200 | 503 database unavailable |

### POST /bookings

Request:

```json
{
  "passenger_name": "Amina B.",
  "origin": "Mostaganem",
  "destination": "Oran",
  "travel_date": "2026-12-20"
}
```

Response `201`:

```json
{
  "booking_id": 1,
  "ticket_id": "3f6c2a1e-8b0d-4c7e-9a52-1d2f3e4a5b6c",
  "status": "ACTIVE",
  "qr_url": "/tickets/3f6c2a1e-8b0d-4c7e-9a52-1d2f3e4a5b6c/qr"
}
```

### GET /bookings/{booking_id}

Response `200`:

```json
{
  "booking_id": 1,
  "passenger_name": "Amina B.",
  "origin": "Mostaganem",
  "destination": "Oran",
  "travel_date": "2026-12-20",
  "created_at": "2026-12-03T14:00:00Z",
  "ticket_id": "3f6c2a1e-8b0d-4c7e-9a52-1d2f3e4a5b6c",
  "status": "ACTIVE"
}
```

### GET /tickets/{ticket_id}

Response `200`:

```json
{
  "ticket_id": "3f6c2a1e-8b0d-4c7e-9a52-1d2f3e4a5b6c",
  "booking_id": 1,
  "status": "ACTIVE"
}
```

`status` is `ACTIVE` (never used) or `USED` (already validated).

## Validation Service – port 8001

| Method | Path | Purpose | Success | Errors |
|---|---|---|---|---|
| POST | `/validate` | Validate a scanned ticket | 200 valid | 404 unknown ticket, 409 already used, 503 booking service unreachable |
| GET | `/validations` | List validation records | 200 | – |
| GET | `/stats` | Counters for monitoring | 200 | – |
| GET | `/health` | Liveness check | 200 | – |
| GET | `/ready` | Readiness check (database reachable) | 200 | 503 database unavailable |

### POST /validate

Request:

```json
{ "ticket_id": "3f6c2a1e-8b0d-4c7e-9a52-1d2f3e4a5b6c" }
```

Flow:

1. The Validation Service calls `GET {BOOKING_SERVICE_URL}/tickets/{ticket_id}` (service-to-service communication).
2. Unknown ticket: `404`.
3. It inserts a row in `validations`. The `UNIQUE (ticket_id)` constraint makes a second scan fail: `409`.
4. The ticket status becomes `USED`.

Response `200`:

```json
{ "ticket_id": "3f6c2a1e-8b0d-4c7e-9a52-1d2f3e4a5b6c", "valid": true, "validated_at": "2026-12-20T08:15:00Z" }
```

Response `409`:

```json
{ "ticket_id": "3f6c2a1e-8b0d-4c7e-9a52-1d2f3e4a5b6c", "valid": false, "reason": "Ticket already used" }
```

### GET /stats

```json
{ "total_validations": 42, "rejected": 3 }
```

`total_validations` comes from the database. `rejected` (unknown or already used scans) is counted in memory by each instance and restarts at 0 when the container or pod restarts.

## Database fields the services expect (to confirm with Student 2)

| Table | Columns used by the services |
|---|---|
| `bookings` | `id`, `passenger_name`, `origin`, `destination`, `travel_date`, `created_at` |
| `tickets` | `ticket_id` (UUID, PK), `booking_id` (FK), `status` (`ACTIVE`/`USED`), `created_at` |
| `validations` | `id`, `ticket_id` (UNIQUE, FK), `validated_at`, `result` |

## Environment variables read by the services

| Variable | Used by | Example (local) |
|---|---|---|
| `DB_HOST` | both | `db` |
| `DB_PORT` | both | `5432` |
| `DB_NAME` | both | `transit` |
| `DB_USER` | both | `transit` |
| `DB_PASSWORD` | both | set in `.env`, never committed |
| `BOOKING_SERVICE_URL` | validation-service | `http://booking-service:8000` |

## Run commands (for Docker and Kubernetes)

- Booking Service: `uvicorn app.main:app --host 0.0.0.0 --port 8000` (working directory `booking-service/`)
- Validation Service: `uvicorn app.main:app --host 0.0.0.0 --port 8001` (working directory `validation-service/`)

## Confirmed for integration (Student 1, 6 Dec 2026)

Tested end to end with `docker compose up --build` on `dev`.

| Item | Booking Service | Validation Service |
|---|---|---|
| Container port | 8000 | 8001 |
| Liveness probe | `GET /health` | `GET /health` |
| Readiness probe | `GET /ready` | `GET /ready` |
| Env vars | `DB_HOST DB_PORT DB_NAME DB_USER DB_PASSWORD` | same + `BOOKING_SERVICE_URL` |
| Value in Compose and Kubernetes | – | `BOOKING_SERVICE_URL=http://booking-service:8000` |
| Start command | `uvicorn app.main:app --host 0.0.0.0 --port 8000` | `uvicorn app.main:app --host 0.0.0.0 --port 8001` |
| Tests (no database needed) | `cd booking-service && pytest` | `cd validation-service && pytest` |

`VALIDATION_SERVICE_URL`, listed in `docs/contract.md`, is not read by any service: nothing calls the Validation Service internally.
The Kubernetes Service names must be `booking-service`, `validation-service` and `db` so these values work unchanged.
