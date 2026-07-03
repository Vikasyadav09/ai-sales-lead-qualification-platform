from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class LeadDocumentResponse(BaseModel):
    id: UUID
    lead_id: UUID
    filename: str
    content_type: str | None
    file_size: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
