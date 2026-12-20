"""Request and response bodies, as defined in docs/api-contract.md."""
from datetime import date, datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


class BookingCreate(BaseModel):
    passenger_name: str = Field(min_length=1, max_length=150)
    origin: str = Field(min_length=1, max_length=150)
    destination: str = Field(min_length=1, max_length=150)
    travel_date: date


class BookingCreated(BaseModel):
    booking_id: int
    ticket_id: UUID
    status: Literal["ACTIVE", "USED"]
    qr_url: str


class BookingOut(BaseModel):
    booking_id: int
    passenger_name: str
    origin: str
    destination: str
    travel_date: date
    created_at: datetime
    ticket_id: UUID
    status: Literal["ACTIVE", "USED"]


class TicketOut(BaseModel):
    ticket_id: UUID
    booking_id: int
    status: Literal["ACTIVE", "USED"]
