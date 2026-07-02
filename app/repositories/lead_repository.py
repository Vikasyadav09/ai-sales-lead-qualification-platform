from uuid import UUID

from sqlalchemy import func
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.models.lead import Lead
from app.schemas.lead import LeadCreate
from app.schemas.lead import LeadFilter
from app.schemas.lead import LeadUpdate
from app.models.enums import LeadStatus


class LeadRepository:

    @staticmethod
    def create(
        db: Session,
        lead_data: LeadCreate,
        organization_id: UUID,
        lead_score: int = 0,
        ai_category: str | None = None,
        ai_reason: str | None = None,
    ) -> Lead:

        lead = Lead(
            **lead_data.model_dump(),
            organization_id=organization_id,
            lead_score=lead_score,
            ai_category=ai_category,
            ai_reason=ai_reason,
        )

        db.add(lead)
        db.commit()
        db.refresh(lead)

        return lead

    @staticmethod
    def get_by_id(
        db: Session,
        lead_id: UUID,
        organization_id: UUID,
    ) -> Lead | None:

        return (
            db.query(Lead)
            .filter(
                Lead.id == lead_id,
                Lead.organization_id == organization_id,
                Lead.is_deleted.is_(False),
            )
            .first()
        )

    @staticmethod
    def list(
        db: Session,
        organization_id: UUID,
        filters: LeadFilter,
        current_user=None,
    ):

        query = db.query(Lead).filter(
            Lead.organization_id == organization_id,
            Lead.is_deleted.is_(False),
        )
        # Sales reps can only see their own leads
        if (
            current_user
            and current_user.role.name == "Sales Rep"
        ):
            query = query.filter(
                Lead.assigned_to == current_user.id
            )

        if filters.status:
            query = query.filter(
                Lead.status == filters.status
            )

        if filters.assigned_to:
            query = query.filter(
                Lead.assigned_to == filters.assigned_to
            )

        if filters.company:
            query = query.filter(
                Lead.company.ilike(
                    f"%{filters.company}%"
                )
            )

        if filters.search:
            search_term = f"%{filters.search}%"

            query = query.filter(
                or_(
                    Lead.first_name.ilike(search_term),
                    Lead.last_name.ilike(search_term),
                    Lead.email.ilike(search_term),
                    Lead.company.ilike(search_term),
                )
            )

        total = query.with_entities(
            func.count(Lead.id)
        ).scalar()

        items = (
            query
            .order_by(Lead.created_at.desc())
            .offset(
                (filters.page - 1)
                * filters.page_size
            )
            .limit(filters.page_size)
            .all()
        )

        return {
            "total": total,
            "page": filters.page,
            "page_size": filters.page_size,
            "items": items,
        }

    @staticmethod
    def update(
        db: Session,
        lead: Lead,
        lead_data: LeadUpdate,
    ) -> Lead:

        update_data = lead_data.model_dump(
            exclude_unset=True,
        )

        for field, value in update_data.items():
            setattr(
                lead,
                field,
                value,
            )

        db.commit()
        db.refresh(lead)

        return lead
    @staticmethod
    def save(
        db: Session,
        lead: Lead,
    ) -> Lead:

        db.commit()
        db.refresh(lead)

        return lead    

    @staticmethod
    def soft_delete(
        db: Session,
        lead: Lead,
    ) -> None:

        lead.is_deleted = True

        db.commit()
    @staticmethod
    def get_by_id_global(
        db: Session,
        lead_id: UUID,
    ) -> Lead | None:

        return (
            db.query(Lead)
            .filter(
                Lead.id == lead_id,
                Lead.is_deleted.is_(False),
            )
            .first()
        ) 
    @staticmethod
    def update_ai_score(
        db: Session,
        lead: Lead,
        lead_score: int,
        ai_category: str,
        ai_reason: str,
    ) -> Lead:

        lead.lead_score = lead_score
        lead.ai_category = ai_category
        lead.ai_reason = ai_reason

        db.commit()
        db.refresh(lead)

        return lead       
    @staticmethod
    def update_ai_summary(
        db: Session,
        lead: Lead,
        ai_summary: str,
    ) -> Lead:

        lead.ai_summary = ai_summary

        db.commit()
        db.refresh(lead)

        return lead    
    @staticmethod
    def update_email_draft(
        db: Session,
        lead: Lead,
        email_subject: str,
        email_body: str,
    ) -> Lead:

        lead.email_subject = email_subject
        lead.email_body = email_body

        db.commit()
        db.refresh(lead)

        return lead    
    @staticmethod
    def update_status(
        db: Session,
        lead: Lead,
        status: LeadStatus,
    ) -> Lead:
        lead.status = status

        db.commit()
        db.refresh(lead)

        return lead  
    @staticmethod
    def assign_lead(
        db: Session,
        lead: Lead,
        user_id: UUID,
    ) -> Lead:
        lead.assigned_to = user_id

        db.commit()
        db.refresh(lead)

        return lead      