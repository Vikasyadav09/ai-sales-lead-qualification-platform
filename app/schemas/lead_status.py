from pydantic import BaseModel

from app.models.enums import LeadStatus


class LeadStatusUpdate(BaseModel):
    status: LeadStatus