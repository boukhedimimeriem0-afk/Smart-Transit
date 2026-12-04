"""Booking Service: creates bookings, issues tickets and their QR codes.

Endpoints are defined in docs/api-contract.md.
"""
from fastapi import FastAPI

app = FastAPI(
    title="Smart Transit – Booking Service",
    version="0.1.0",
    description="Creates passenger bookings and QR tickets.",
)


@app.get("/health", tags=["health"])
def health() -> dict:
    """Liveness check used by Docker and Kubernetes. Does not touch the database."""
    return {"status": "ok", "service": "booking-service"}
