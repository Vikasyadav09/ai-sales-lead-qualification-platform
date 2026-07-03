from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class DocumentResponse(BaseModel):
    id: UUID
    filename: str
    status: str
    content_type: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class KnowledgeSearchResponse(BaseModel):
    document_id: UUID
    filename: str
    chunk: str
    score: float
