from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr


class SendLeadEmailRequest(BaseModel):
    to_email: EmailStr | None = None
    subject: str
    body: str


class EmailHistoryResponse(BaseModel):
    id: UUID
    lead_id: UUID
    sent_by: UUID
    to_email: str
    subject: str
    body: str
    provider: str
    status: str
    sent_at: datetime | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
