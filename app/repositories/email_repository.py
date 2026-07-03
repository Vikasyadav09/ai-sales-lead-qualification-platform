from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.email_history import EmailHistory


class EmailRepository:
    @staticmethod
    def create(db: Session, organization_id: UUID, lead_id: UUID, sent_by: UUID, to_email: str, subject: str, body: str, provider: str = "mock", status: str = "sent"):
        email = EmailHistory(
            organization_id=organization_id,
            lead_id=lead_id,
            sent_by=sent_by,
            to_email=to_email,
            subject=subject,
            body=body,
            provider=provider,
            status=status,
            sent_at=datetime.now(timezone.utc),
        )
        db.add(email)
        db.commit()
        db.refresh(email)
        return email

    @staticmethod
    def list_by_lead(db: Session, organization_id: UUID, lead_id: UUID):
        return (
            db.query(EmailHistory)
            .filter(
                EmailHistory.organization_id == organization_id,
                EmailHistory.lead_id == lead_id,
            )
            .order_by(EmailHistory.created_at.desc())
            .all()
        )
