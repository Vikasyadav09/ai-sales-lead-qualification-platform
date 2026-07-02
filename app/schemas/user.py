from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    full_name: str = Field(
        min_length=2,
        max_length=255,
    )
    password: str = Field(
        min_length=8,
        max_length=128,
    )

    organization_id: UUID
    role_id: UUID


class UserResponse(BaseModel):
    id: UUID
    email: EmailStr
    full_name: str
    organization_id: UUID
    role_id: UUID
    is_active: bool

    model_config = {
        "from_attributes": True,
    }