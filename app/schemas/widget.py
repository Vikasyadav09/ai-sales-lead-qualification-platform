from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr


class WidgetSessionCreate(BaseModel):
    organization_id: UUID
    visitor_id: str


class WidgetIdentifyRequest(BaseModel):
    session_id: UUID
    email: EmailStr | None = None
    name: str | None = None


class WidgetMessageCreate(BaseModel):
    session_id: UUID
    message: str


class WidgetSessionResponse(BaseModel):
    id: UUID
    organization_id: UUID
    visitor_id: str
    visitor_email: str | None
    visitor_name: str | None
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class WidgetMessageResponse(BaseModel):
    id: UUID
    conversation_id: UUID
    sender: str
    message: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class WidgetChatResponse(BaseModel):
    user_message: WidgetMessageResponse
    bot_message: WidgetMessageResponse
