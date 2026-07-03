import uuid

from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database.base import Base
from app.models.mixins import AuditMixin, UUIDMixin


class IntegrationConnection(Base, UUIDMixin, AuditMixin):
    __tablename__ = "integration_connections"

    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id"),
        nullable=False,
        index=True,
    )
    provider: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(50), default="disconnected", nullable=False)
    access_token_encrypted: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    refresh_token_encrypted: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    field_mapping: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class LeadCaptureSource(Base, UUIDMixin, AuditMixin):
    __tablename__ = "lead_capture_sources"

    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id"),
        nullable=False,
        index=True,
    )
    provider: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="active", nullable=False)
    config: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
