from datetime import datetime
from uuid import UUID
from pydantic import BaseModel
from pydantic import ConfigDict


class LeadActivityResponse(BaseModel):
    id: UUID
    lead_id: UUID
    user_id: UUID | None

    activity_type: str
    description: str | None

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )