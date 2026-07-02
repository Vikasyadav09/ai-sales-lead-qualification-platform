from app.core.celery_app import celery_app
from app.core.database.session import SessionLocal
from app.repositories.lead_repository import LeadRepository
from app.services.ai_scoring_service import AILeadScoringService
from uuid import UUID
from app.tasks.email_draft_task import (
            lead_email_task,
        )
from app.repositories.lead_activity_repository import (
    LeadActivityRepository,
)        
import logging

logger = logging.getLogger(__name__)

@celery_app.task(
    bind=True,
    name="lead_summary_task",
    queue="ai_queue",
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)

def lead_summary_task(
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

        summary = AILeadScoringService.generate_summary(
            company=lead.company,
            job_title=lead.job_title,
            source=lead.source,
            notes=lead.notes,
        )

        LeadRepository.update_ai_summary(
            db=db,
            lead=lead,
            ai_summary=summary,
        )
        LeadActivityRepository.create(
            db=db,
            lead_id=lead.id,
            user_id=None,
            activity_type="AI_SUMMARY",
            description="AI summary generated.",
        )
        

        lead_email_task.delay(
            str(lead.id)
        )

        return (
            f"Summary generated for Lead {lead_id}"
        )

    except Exception as e:
        db.rollback()
        logger.error(f"Error occurred while generating summary for Lead {lead_id}: {e}")
        raise self.retry(exc=e)

    finally:
        db.close()
