from uuid import UUID

from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import Text
from sqlalchemy import Enum as SQLEnum

from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import relationship

from app.core.database.base import Base
from app.models.enums import LeadStatus

from app.models.mixins import (
    AuditMixin,
    SoftDeleteMixin,
    UUIDMixin,
)


class Lead(
    Base,
    UUIDMixin,
    AuditMixin,
    SoftDeleteMixin,
):
    __tablename__ = "leads"

    organization_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("organizations.id"),
        nullable=False,
        index=True,
    )

    assigned_to: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=True,
        index=True,
    )

    first_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    last_name: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    email: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        index=True,
    )

    phone: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    company: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    job_title: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    source: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    status: Mapped[LeadStatus] = mapped_column(
        SQLEnum(LeadStatus, name="lead_status"),
        default=LeadStatus.NEW,
        nullable=False,
    )

    lead_score: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    ai_category: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    ai_reason: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    ai_summary: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    email_subject: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    email_body: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    organization = relationship(
        "Organization",
        back_populates="leads",
    )

    assignee = relationship(
        "User",
        back_populates="assigned_leads",
    )
    lead_notes = relationship(
    "LeadNote",
    back_populates="lead",
    cascade="all, delete-orphan",
)

    activities = relationship(
        "LeadActivity",
        back_populates="lead",
        cascade="all, delete-orphan",
    )
    notes_history = relationship(
    "LeadNote",
    back_populates="lead",
    )
    activities = relationship(
    "LeadActivity",
    back_populates="lead",
    cascade="all, delete-orphan",
    )
    assignee = relationship(
    "User",
    back_populates="assigned_leads",
    )