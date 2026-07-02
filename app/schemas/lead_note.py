from datetime import datetime
from uuid import UUID
from pydantic import BaseModel
from pydantic import ConfigDict


class LeadNoteCreate(BaseModel):
    note: str


class LeadNoteResponse(BaseModel):
    id: UUID
    lead_id: UUID
    user_id: UUID
    note: str
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )