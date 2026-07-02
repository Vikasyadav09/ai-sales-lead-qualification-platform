from typing import TYPE_CHECKING
from sqlalchemy.orm import relationship

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database.base import Base
from app.models.mixins import (
    AuditMixin,
    SoftDeleteMixin,
    UUIDMixin,
)

if TYPE_CHECKING:
    from app.models.user import User


class Organization(
    Base,
    UUIDMixin,
    AuditMixin,
    SoftDeleteMixin,
):
    __tablename__ = "organizations"

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True,
    )

    domain: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        unique=True,
    )

    users: Mapped[list["User"]] = relationship(
        "User",
        back_populates="organization",
    )
    leads = relationship(
    "Lead",
    back_populates="organization",
)