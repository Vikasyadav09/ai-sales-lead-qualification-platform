from uuid import UUID
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.lead import Lead


class DashboardRepository:

    @staticmethod
    def total_leads(
        db: Session,
        organization_id: UUID,
    ):
        return (
            db.query(func.count(Lead.id))
            .filter(
                Lead.organization_id == organization_id,
                Lead.is_deleted.is_(False),
            )
            .scalar()
        )

    @staticmethod
    def hot_leads(
        db: Session,
        organization_id: UUID,
    ):
        return (
            db.query(func.count(Lead.id))
            .filter(
                Lead.organization_id == organization_id,
                Lead.ai_category == "HOT",
                Lead.is_deleted.is_(False),
            )
            .scalar()
        )

    @staticmethod
    def warm_leads(
        db: Session,
        organization_id: UUID,
    ):
        return (
            db.query(func.count(Lead.id))
            .filter(
                Lead.organization_id == organization_id,
                Lead.ai_category == "WARM",
                Lead.is_deleted.is_(False),
            )
            .scalar()
        )

    @staticmethod
    def cold_leads(
        db: Session,
        organization_id: UUID,
    ):
        return (
            db.query(func.count(Lead.id))
            .filter(
                Lead.organization_id == organization_id,
                Lead.ai_category == "COLD",
                Lead.is_deleted.is_(False),
            )
            .scalar()
        )

    @staticmethod
    def average_score(
        db: Session,
        organization_id: UUID,
    ):
        score = (
            db.query(func.avg(Lead.lead_score))
            .filter(
                Lead.organization_id == organization_id,
                Lead.is_deleted.is_(False),
            )
            .scalar()
        )

        return round(score or 0, 2)

    @staticmethod
    def get_leads_by_source(
        db: Session,
        organization_id: UUID,
    ):
        results = (
            db.query(
                Lead.source,
                func.count(Lead.id)
            )
            .filter(
                Lead.organization_id == organization_id
            )
            .group_by(
                Lead.source
            )
            .all()
        )

        return [
            {
                "source": source,
                "count": count,
            }
            for source, count in results
        ]

    @staticmethod
    def get_leads_by_status(
        db: Session,
        organization_id: UUID,
    ):
        results = (
            db.query(
                Lead.status,
                func.count(Lead.id)
            )
            .filter(
                Lead.organization_id == organization_id
            )
            .group_by(
                Lead.status
            )
            .all()
        )

        return [
            {
                "status": status.value,
                "count": count,
            }
            for status, count in results
        ]

    @staticmethod
    def recent_leads(
        db: Session,
        organization_id: UUID,
    ):
        return (
            db.query(Lead)
            .filter(
                Lead.organization_id == organization_id,
                Lead.is_deleted.is_(False),
            )
            .order_by(
                Lead.created_at.desc()
            )
            .limit(10)
            .all()
        )