from uuid import UUID

from app.core.celery_app import celery_app
from app.core.database.session import SessionLocal
from app.repositories.lead_repository import LeadRepository
from app.repositories.lead_activity_repository import (
    LeadActivityRepository,
)
from app.services.ai_scoring_service import AILeadScoringService
import logging

logger = logging.getLogger(__name__)


@celery_app.task(
    bind=True,
    name="lead_email_task",
    queue="email_queue",
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)

def lead_email_task(
    self,
    lead_id: str,
):
    db = SessionLocal()

    try:
        lead = LeadRepository.get_by_id_global(
            db=db,
            lead_id=UUID(lead_id),
        )

        if not lead:
            return f"Lead {lead_id} not found."

        email = AILeadScoringService.generate_email_draft(
            company=lead.company,
            job_title=lead.job_title,
            source=lead.source,
            notes=lead.notes,
        )

        LeadRepository.update_email_draft(
            db=db,
            lead=lead,
            email_subject=email["subject"],
            email_body=email["body"],
        )
        LeadActivityRepository.create(
            db=db,
            lead_id=lead.id,
            user_id=None,
            activity_type="EMAIL_DRAFT",
            description="AI email draft generated.",
        )

        return f"Email generated for Lead {lead_id}"

    except Exception as e:
        db.rollback()
        logger.error(f"Error occurred while generating email for Lead {lead_id}: {e}")
        raise self.retry(exc=e)

    finally:
        db.close()
        