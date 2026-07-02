from app.core.celery_app import celery_app

import app.tasks.ai_tasks
import app.tasks.summary_task
import app.tasks.email_draft_task
import app.tasks.notification_tasks
import app.tasks.report_tasks

app = celery_app