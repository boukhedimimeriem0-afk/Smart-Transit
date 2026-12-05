"""Calls to the Booking Service (service-to-service communication)."""
from uuid import UUID

import httpx

from app import config


class BookingServiceUnavailable(Exception):
    """The Booking Service could not be reached or answered with a server error."""


def fetch_ticket(ticket_id: UUID) -> dict | None:
    """Return the ticket from GET /tickets/{ticket_id}, or None if it does not exist."""
    url = f"{config.BOOKING_SERVICE_URL}/tickets/{ticket_id}"
    try:
        response = httpx.get(url, timeout=config.BOOKING_TIMEOUT_SECONDS)
    except httpx.HTTPError as exc:
        raise BookingServiceUnavailable(str(exc)) from exc
    if response.status_code == 404:
        return None
    if response.status_code != 200:
        raise BookingServiceUnavailable(f"Booking Service answered {response.status_code}")
    return response.json()
