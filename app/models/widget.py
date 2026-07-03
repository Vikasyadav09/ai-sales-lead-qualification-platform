import uuid

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database.base import Base
from app.models.mixins import AuditMixin, UUIDMixin


class WidgetConversation(Base, UUIDMixin, AuditMixin):
    __tablename__ = "widget_conversations"

    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id"),
        nullable=False,
        index=True,
    )
    visitor_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    visitor_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    visitor_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="open", nullable=False)

    messages = relationship("WidgetMessage", back_populates="conversation")


class WidgetMessage(Base, UUIDMixin, AuditMixin):
    __tablename__ = "widget_messages"

    conversation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("widget_conversations.id"),
        nullable=False,
        index=True,
    )
    sender: Mapped[str] = mapped_column(String(50), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)

    conversation = relationship("WidgetConversation", back_populates="messages")


class WidgetEvent(Base, UUIDMixin, AuditMixin):
    __tablename__ = "widget_events"

    conversation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("widget_conversations.id"),
        nullable=False,
        index=True,
    )
    event_type: Mapped[str] = mapped_column(String(100), nullable=False)
    payload: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
