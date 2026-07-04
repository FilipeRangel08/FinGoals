"""Schemas (DTOs) do módulo households."""

import uuid

from pydantic import BaseModel, ConfigDict


class HouseholdRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    settlement_currency: str
