import uuid
from datetime import date, datetime, timezone

import psycopg
from fastapi.testclient import TestClient

from app import main
from app.qr import ticket_qr_png
from tests.fakes import use_fake_db

client = TestClient(main.app)
TICKET = uuid.UUID("3f6c2a1e-8b0d-4c7e-9a52-1d2f3e4a5b6c")
BODY = {"passenger_name": "Amina B.", "origin": "Mostaganem", "destination": "Oran", "travel_date": "2026-12-20"}


def test_create_booking_returns_ticket_and_qr_url(monkeypatch):
    conn = use_fake_db(monkeypatch, main, [{"id": 7}, {"ticket_id": TICKET, "status": "ACTIVE"}])
    response = client.post("/bookings", json=BODY)
    assert response.status_code == 201
    assert response.json() == {
        "booking_id": 7,
        "ticket_id": str(TICKET),
        "status": "ACTIVE",
        "qr_url": f"/tickets/{TICKET}/qr",
    }
    assert "INSERT INTO bookings" in conn.queries[0][0]
    assert "INSERT INTO tickets" in conn.queries[1][0]


def test_create_booking_rejects_empty_name():
    response = client.post("/bookings", json={**BODY, "passenger_name": ""})
    assert response.status_code == 422


def test_create_booking_rejects_bad_date():
    response = client.post("/bookings", json={**BODY, "travel_date": "tomorrow"})
    assert response.status_code == 422


def test_get_booking(monkeypatch):
    row = {"booking_id": 7, "passenger_name": "Amina B.", "origin": "Mostaganem", "destination": "Oran",
           "travel_date": date(2026, 12, 20), "created_at": datetime(2026, 12, 3, tzinfo=timezone.utc),
           "ticket_id": TICKET, "status": "ACTIVE"}
    use_fake_db(monkeypatch, main, [row])
    response = client.get("/bookings/7")
    assert response.status_code == 200
    assert response.json()["ticket_id"] == str(TICKET)


def test_unknown_booking_returns_404(monkeypatch):
    use_fake_db(monkeypatch, main, [None])
    assert client.get("/bookings/999").status_code == 404


def test_get_ticket(monkeypatch):
    use_fake_db(monkeypatch, main, [{"ticket_id": TICKET, "booking_id": 7, "status": "USED"}])
    response = client.get(f"/tickets/{TICKET}")
    assert response.status_code == 200
    assert response.json() == {"ticket_id": str(TICKET), "booking_id": 7, "status": "USED"}


def test_unknown_ticket_returns_404(monkeypatch):
    use_fake_db(monkeypatch, main, [None])
    assert client.get(f"/tickets/{TICKET}").status_code == 404


def test_malformed_ticket_id_returns_422():
    assert client.get("/tickets/not-a-uuid").status_code == 422


def test_ticket_qr_is_png(monkeypatch):
    use_fake_db(monkeypatch, main, [{"ticket_id": TICKET, "booking_id": 7, "status": "ACTIVE"}])
    response = client.get(f"/tickets/{TICKET}/qr")
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"
    assert response.content.startswith(b"\x89PNG")


def test_qr_generator_returns_png():
    assert ticket_qr_png(str(TICKET)).startswith(b"\x89PNG")


def test_database_down_returns_503(monkeypatch):
    def broken_connection():
        raise psycopg.OperationalError("connection refused")

    monkeypatch.setattr(main, "get_connection", broken_connection)
    response = client.get("/bookings/1")
    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}


def test_ready_checks_database(monkeypatch):
    use_fake_db(monkeypatch, main, [])
    assert client.get("/ready").json() == {"status": "ready", "service": "booking-service"}
