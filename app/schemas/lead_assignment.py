from uuid import UUID
from pydantic import BaseModel


class LeadAssignRequest(BaseModel):
    assigned_to: UUID