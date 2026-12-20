"""Validation Service: validates scanned QR tickets and refuses a second use.

Endpoints are defined in docs/api-contract.md.
"""
import threading
from uuid import UUID

import psycopg
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.booking_client import BookingServiceUnavailable, fetch_ticket
from app.db import get_connection
from app.schemas import StatsOut, ValidateRequest, ValidationOut

app = FastAPI(
    title="Smart Transit – Validation Service",
    version="0.2.0",
    description="Validates QR tickets and prevents a ticket from being used twice.",
)

# Rejected scans (unknown or already used tickets). They cannot be stored in the
# validations table (ticket_id is UNIQUE and must exist), so this counter lives in
# memory and is per instance: it restarts at 0 when the pod or container restarts.
_rejected = 0
_rejected_lock = threading.Lock()


def _reject(ticket_id: UUID, status_code: int, reason: str) -> JSONResponse:
    global _rejected
    with _rejected_lock:
        _rejected += 1
    return JSONResponse(
        status_code=status_code,
        content={"ticket_id": str(ticket_id), "valid": False, "reason": reason},
    )


@app.exception_handler(psycopg.OperationalError)
def database_unavailable(request: Request, exc: psycopg.OperationalError) -> JSONResponse:
    """Database down or unreachable: answer 503 instead of a bare 500."""
    return JSONResponse(status_code=503, content={"detail": "Database unavailable"})


@app.get("/health", tags=["health"])
def health() -> dict:
    """Liveness check used by Docker and Kubernetes. Does not touch the database."""
    return {"status": "ok", "service": "validation-service"}


@app.get("/ready", tags=["health"])
def ready() -> dict:
    """Readiness check: the service can reach the database (Kubernetes readinessProbe)."""
    with get_connection() as conn:
        conn.execute("SELECT 1")
    return {"status": "ready", "service": "validation-service"}


@app.post(
    "/validate",
    tags=["validation"],
    responses={404: {"description": "Unknown ticket"}, 409: {"description": "Ticket already used"},
               503: {"description": "Booking Service unreachable"}},
)
def validate(body: ValidateRequest):
    """Check the ticket with the Booking Service, then record its single use."""
    try:
        ticket = fetch_ticket(body.ticket_id)
    except BookingServiceUnavailable:
        return JSONResponse(
            status_code=503,
            content={"ticket_id": str(body.ticket_id), "valid": False,
                     "reason": "Booking Service unavailable"},
        )
    if ticket is None:
        return _reject(body.ticket_id, 404, "Unknown ticket")
    if ticket["status"] == "USED":
        return _reject(body.ticket_id, 409, "Ticket already used")

    # The UNIQUE constraint on validations.ticket_id is the real guard: if two scans
    # arrive at the same time, only one insert succeeds.
    try:
        with get_connection() as conn:
            row = conn.execute(
                "INSERT INTO validations (ticket_id, result) VALUES (%s, 'VALID') RETURNING validated_at",
                (body.ticket_id,),
            ).fetchone()
            conn.execute("UPDATE tickets SET status = 'USED' WHERE ticket_id = %s", (body.ticket_id,))
    except psycopg.errors.UniqueViolation:
        return _reject(body.ticket_id, 409, "Ticket already used")

    return {"ticket_id": str(body.ticket_id), "valid": True,
            "validated_at": row["validated_at"].isoformat()}


@app.get("/validations", response_model=list[ValidationOut], tags=["validation"])
def list_validations(limit: int = 100) -> list[ValidationOut]:
    """Most recent validations first."""
    limit = max(1, min(limit, 500))
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, ticket_id, validated_at, result FROM validations ORDER BY validated_at DESC LIMIT %s",
            (limit,),
        ).fetchall()
    return [ValidationOut(**r) for r in rows]


@app.get("/stats", response_model=StatsOut, tags=["monitoring"])
def stats() -> StatsOut:
    """Counters for monitoring the number of ticket validations."""
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) AS n FROM validations").fetchone()["n"]
    return StatsOut(total_validations=total, rejected=_rejected)
