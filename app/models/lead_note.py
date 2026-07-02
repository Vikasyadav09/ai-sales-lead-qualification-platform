from uuid import UUID

from sqlalchemy import ForeignKey
from sqlalchemy import Text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import relationship

from app.core.database.base import Base
from app.models.mixins import (
    UUIDMixin,
    AuditMixin,
)


class LeadNote(
    Base,
    UUIDMixin,
    AuditMixin,
):
    __tablename__ = "lead_notes"

    lead_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey(
            "leads.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    user_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey(
            "users.id",
            ondelete="SET NULL",
        ),
        nullable=True,
    )

    note: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    lead = relationship(
        "Lead",
        back_populates="lead_notes",
    )

    user = relationship(
        "User",
    )