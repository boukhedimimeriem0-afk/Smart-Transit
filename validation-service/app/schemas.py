"""Request and response bodies, as defined in docs/api-contract.md."""
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class ValidateRequest(BaseModel):
    ticket_id: UUID


class ValidationOut(BaseModel):
    id: int
    ticket_id: UUID
    validated_at: datetime
    result: str


class StatsOut(BaseModel):
    total_validations: int
    rejected: int
