from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import LeadStatus


class LeadCreate(BaseModel):
    first_name: str = Field(..., max_length=100)
    last_name: Optional[str] = Field(None, max_length=100)

    email: Optional[str] = Field(None, max_length=255)
    phone: Optional[str] = Field(None, max_length=50)

    company: Optional[str] = Field(None, max_length=255)
    job_title: Optional[str] = Field(None, max_length=255)

    source: Optional[str] = Field(None, max_length=100)

    assigned_to: Optional[UUID] = None

    notes: Optional[str] = None


class LeadUpdate(BaseModel):
    first_name: Optional[str] = Field(None, max_length=100)
    last_name: Optional[str] = Field(None, max_length=100)

    email: Optional[str] = Field(None, max_length=255)
    phone: Optional[str] = Field(None, max_length=50)

    company: Optional[str] = Field(None, max_length=255)
    job_title: Optional[str] = Field(None, max_length=255)

    source: Optional[str] = Field(None, max_length=100)

    assigned_to: Optional[UUID] = None

    status: Optional[LeadStatus] = None

    notes: Optional[str] = None

    lead_score: Optional[int] = Field(None, ge=0, le=100)


class LeadResponse(BaseModel):
    id: UUID

    organization_id: UUID
    assigned_to: Optional[UUID]

    first_name: str
    last_name: Optional[str]

    email: Optional[str]
    phone: Optional[str]

    company: Optional[str]
    job_title: Optional[str]

    source: Optional[str]

    status: LeadStatus

    lead_score: int
    ai_category: Optional[str]

    ai_reason: Optional[str]
    
    email_subject: str | None = None
    email_body: str | None = None

    notes: Optional[str]

    created_at: datetime
    updated_at: datetime

    is_deleted: bool

    model_config = ConfigDict(
        from_attributes=True,
    )


class LeadListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[LeadResponse]


class LeadFilter(BaseModel):
    status: Optional[LeadStatus] = None

    assigned_to: Optional[UUID] = None

    company: Optional[str] = None

    search: Optional[str] = None

    page: int = Field(
        default=1,
        ge=1,
    )

    page_size: int = Field(
        default=20,
        ge=1,
        le=100,
    )