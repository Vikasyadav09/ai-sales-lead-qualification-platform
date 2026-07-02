from uuid import UUID
from sqlalchemy.orm import Session

from app.models.lead_activity import LeadActivity


class LeadActivityRepository:

    @staticmethod
    def create(
        db: Session,
        lead_id: UUID,
        user_id: UUID | None,
        activity_type: str,
        description: str,
    ):

        activity = LeadActivity(
            lead_id=lead_id,
            user_id=user_id,
            activity_type=activity_type,
            description=description,
        )

        db.add(activity)
        db.commit()
        db.refresh(activity)

        return activity

    @staticmethod
    def get_by_lead(
        db: Session,
        lead_id: UUID,
    ):
        return (
            db.query(LeadActivity)
            .filter(
                LeadActivity.lead_id == lead_id
            )
            .order_by(
                LeadActivity.created_at.desc()
            )
            .all()
        )