from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class IntegrationConnectRequest(BaseModel):
    field_mapping: dict | None = None


class IntegrationResponse(BaseModel):
    id: UUID
    provider: str
    status: str
    field_mapping: dict | None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class LeadCaptureSourceCreate(BaseModel):
    provider: str
    name: str
    config: dict | None = None


class LeadCaptureSourceResponse(BaseModel):
    id: UUID
    provider: str
    name: str
    status: str
    config: dict | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
