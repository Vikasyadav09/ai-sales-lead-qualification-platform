from app.core.celery_app import celery_app
from uuid import UUID
import logging
logger = logging.getLogger(__name__)

from app.core.database.session import SessionLocal
from app.repositories.lead_repository import LeadRepository
from app.services.ai_scoring_service import AILeadScoringService
from app.tasks.summary_task import (
    lead_summary_task,
)
from app.repositories.lead_activity_repository import (
    LeadActivityRepository,
)

@celery_app.task
def test_task():
    logger.info("Running Background Task...")
    return "Celery Working Successfully"



@celery_app.task(
    bind=True,
    name="lead_scoring_task",
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def lead_scoring_task(
    self,
    lead_id: str,
):
    db = SessionLocal()

    try:

        logger.info(f"Starting AI scoring for Lead {lead_id}")

        lead = LeadRepository.get_by_id_global(
            db=db,
            lead_id=UUID(lead_id),
        )

        if not lead:
            logger.info(f"Lead {lead_id} not found.")
            return

        ai_result = AILeadScoringService.score_lead(
            company=lead.company,
            job_title=lead.job_title,
            source=lead.source,
            notes=lead.notes,
        )

        LeadRepository.update_ai_score(
            db=db,
            lead=lead,
            lead_score=ai_result.lead_score,
            ai_category=ai_result.category,
            ai_reason=ai_result.reason,
        )
        LeadActivityRepository.create(
            db=db,
            lead_id=lead.id,
            user_id=None,
            activity_type="AI_SCORE",
            description=f"AI score generated ({ai_result.lead_score})",
        )

        

        logger.info(
            f"Lead {lead.id} scored successfully."
        )

        
        lead_summary_task.delay(
            str(lead.id)
        )

    except Exception as e:
        db.rollback()

        logger.error(
            f"AI Background Task Error: {e}"
        )

        raise self.retry(exc=e)

    finally:

        db.close()