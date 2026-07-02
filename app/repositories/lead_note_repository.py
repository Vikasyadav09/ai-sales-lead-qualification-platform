from sqlalchemy.orm import Session
from app.models.lead_note import LeadNote


class LeadNoteRepository:

    @staticmethod
    def create(
        db: Session,
        lead_id,
        user_id,
        note,
    ):
        obj = LeadNote(
            lead_id=lead_id,
            user_id=user_id,
            note=note,
        )

        db.add(obj)
        db.commit()
        db.refresh(obj)

        return obj

    @staticmethod
    def list_by_lead(
        db: Session,
        lead_id,
    ):
        return (
            db.query(LeadNote)
            .filter(
                LeadNote.lead_id == lead_id
            )
            .order_by(
                LeadNote.created_at.desc()
            )
            .all()
        )