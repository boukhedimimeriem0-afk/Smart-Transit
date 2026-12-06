import uuid
from datetime import datetime, timezone

import httpx
import psycopg
import pytest
from fastapi.testclient import TestClient

from app import booking_client, main
from app.booking_client import BookingServiceUnavailable
from tests.fakes import use_fake_db

client = TestClient(main.app)
TICKET = uuid.UUID("3f6c2a1e-8b0d-4c7e-9a52-1d2f3e4a5b6c")


def scan():
    return client.post("/validate", json={"ticket_id": str(TICKET)})


def booking_says(monkeypatch, ticket):
    monkeypatch.setattr(main, "fetch_ticket", lambda ticket_id: ticket)


def test_valid_ticket_is_accepted_and_marked_used(monkeypatch):
    booking_says(monkeypatch, {"ticket_id": str(TICKET), "booking_id": 1, "status": "ACTIVE"})
    conn = use_fake_db(monkeypatch, main, [{"validated_at": datetime(2026, 12, 20, 8, 15, tzinfo=timezone.utc)}])
    response = scan()
    assert response.status_code == 200
    assert response.json()["valid"] is True
    assert "INSERT INTO validations" in conn.queries[0][0]
    assert "UPDATE tickets SET status = 'USED'" in conn.queries[1][0]


def test_used_ticket_is_rejected_with_409(monkeypatch):
    booking_says(monkeypatch, {"ticket_id": str(TICKET), "booking_id": 1, "status": "USED"})
    response = scan()
    assert response.status_code == 409
    assert response.json() == {"ticket_id": str(TICKET), "valid": False, "reason": "Ticket already used"}


def test_concurrent_second_scan_hits_unique_constraint(monkeypatch):
    booking_says(monkeypatch, {"ticket_id": str(TICKET), "booking_id": 1, "status": "ACTIVE"})
    conn = use_fake_db(monkeypatch, main, [])

    def duplicate(sql, params=None):
        raise psycopg.errors.UniqueViolation("duplicate key")

    conn.execute = duplicate
    assert scan().status_code == 409


def test_unknown_ticket_returns_404(monkeypatch):
    booking_says(monkeypatch, None)
    assert scan().status_code == 404


def test_booking_service_down_returns_503(monkeypatch):
    def down(ticket_id):
        raise BookingServiceUnavailable("connection refused")

    monkeypatch.setattr(main, "fetch_ticket", down)
    assert scan().status_code == 503


def test_malformed_ticket_id_returns_422():
    assert client.post("/validate", json={"ticket_id": "abc"}).status_code == 422


def test_stats_counts_validations(monkeypatch):
    use_fake_db(monkeypatch, main, [{"n": 5}])
    response = client.get("/stats")
    assert response.status_code == 200
    assert response.json()["total_validations"] == 5


def test_database_down_returns_503(monkeypatch):
    def broken_connection():
        raise psycopg.OperationalError("connection refused")

    monkeypatch.setattr(main, "get_connection", broken_connection)
    assert client.get("/stats").status_code == 503


def test_client_returns_none_for_unknown_ticket(monkeypatch):
    monkeypatch.setattr(booking_client.httpx, "get", lambda url, timeout: httpx.Response(404))
    assert booking_client.fetch_ticket(TICKET) is None


def test_client_raises_when_booking_unreachable(monkeypatch):
    def refuse(url, timeout):
        raise httpx.ConnectError("refused")

    monkeypatch.setattr(booking_client.httpx, "get", refuse)
    with pytest.raises(BookingServiceUnavailable):
        booking_client.fetch_ticket(TICKET)


def test_client_calls_booking_service_url(monkeypatch):
    seen = {}

    def fake_get(url, timeout):
        seen["url"] = url
        return httpx.Response(200, json={"ticket_id": str(TICKET), "booking_id": 1, "status": "ACTIVE"})

    monkeypatch.setattr(booking_client.httpx, "get", fake_get)
    monkeypatch.setattr(booking_client.config, "BOOKING_SERVICE_URL", "http://booking-service:8000")
    assert booking_client.fetch_ticket(TICKET)["status"] == "ACTIVE"
    assert seen["url"] == f"http://booking-service:8000/tickets/{TICKET}"
