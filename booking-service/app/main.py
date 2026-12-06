"""Booking Service: creates bookings, issues tickets and their QR codes.

Endpoints are defined in docs/api-contract.md.
"""
from uuid import UUID

import psycopg
from fastapi import FastAPI, HTTPException, Request, Response, status
from fastapi.responses import JSONResponse

from app.db import get_connection
from app.qr import ticket_qr_png
from app.schemas import BookingCreate, BookingCreated, BookingOut, TicketOut

app = FastAPI(
    title="Smart Transit – Booking Service",
    version="0.3.0",
    description="Creates passenger bookings and QR tickets.",
)


@app.exception_handler(psycopg.OperationalError)
def database_unavailable(request: Request, exc: psycopg.OperationalError) -> JSONResponse:
    """Database down or unreachable: answer 503 instead of a bare 500."""
    return JSONResponse(status_code=503, content={"detail": "Database unavailable"})


@app.get("/health", tags=["health"])
def health() -> dict:
    """Liveness check used by Docker and Kubernetes. Does not touch the database."""
    return {"status": "ok", "service": "booking-service"}


@app.get("/ready", tags=["health"])
def ready() -> dict:
    """Readiness check: the service can reach the database (Kubernetes readinessProbe)."""
    with get_connection() as conn:
        conn.execute("SELECT 1")
    return {"status": "ready", "service": "booking-service"}


@app.post("/bookings", response_model=BookingCreated, status_code=status.HTTP_201_CREATED, tags=["bookings"])
def create_booking(body: BookingCreate) -> BookingCreated:
    """Create a booking and its ticket in one transaction."""
    with get_connection() as conn:
        booking = conn.execute(
            """
            INSERT INTO bookings (passenger_name, origin, destination, travel_date)
            VALUES (%s, %s, %s, %s)
            RETURNING id
            """,
            (body.passenger_name, body.origin, body.destination, body.travel_date),
        ).fetchone()
        ticket = conn.execute(
            "INSERT INTO tickets (booking_id) VALUES (%s) RETURNING ticket_id, status",
            (booking["id"],),
        ).fetchone()
    return BookingCreated(
        booking_id=booking["id"],
        ticket_id=ticket["ticket_id"],
        status=ticket["status"],
        qr_url=f"/tickets/{ticket['ticket_id']}/qr",
    )


@app.get("/bookings/{booking_id}", response_model=BookingOut, tags=["bookings"])
def get_booking(booking_id: int) -> BookingOut:
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT b.id AS booking_id, b.passenger_name, b.origin, b.destination,
                   b.travel_date, b.created_at, t.ticket_id, t.status
            FROM bookings b
            JOIN tickets t ON t.booking_id = b.id
            WHERE b.id = %s
            """,
            (booking_id,),
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Booking not found")
    return BookingOut(**row)


def _find_ticket(ticket_id: UUID) -> dict:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT ticket_id, booking_id, status FROM tickets WHERE ticket_id = %s",
            (ticket_id,),
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return row


@app.get("/tickets/{ticket_id}", response_model=TicketOut, tags=["tickets"])
def get_ticket(ticket_id: UUID) -> TicketOut:
    """Ticket status. Called by the Validation Service before validating."""
    return TicketOut(**_find_ticket(ticket_id))


@app.get(
    "/tickets/{ticket_id}/qr",
    tags=["tickets"],
    responses={200: {"content": {"image/png": {}}}},
    response_class=Response,
)
def get_ticket_qr(ticket_id: UUID) -> Response:
    """QR code (PNG) containing the ticket_id."""
    ticket = _find_ticket(ticket_id)
    return Response(content=ticket_qr_png(str(ticket["ticket_id"])), media_type="image/png")
