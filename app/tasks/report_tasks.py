from app.core.celery_app import celery_app
import logging

logger = logging.getLogger(__name__)


@celery_app.task(name="daily_report_task")
def daily_report_task():
    logger.info("Daily Report Generated")
    return "Success"