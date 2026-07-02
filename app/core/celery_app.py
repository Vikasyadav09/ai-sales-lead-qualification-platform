from celery import Celery

celery_app = Celery(
    "ai_sales_platform",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/0",
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)

celery_app.conf.imports = (
    "app.tasks.ai_tasks",
    "app.tasks.summary_task",
    "app.tasks.email_tasks",
    "app.tasks.notification_tasks",
    "app.tasks.email_draft_task",
    "app.tasks.report_tasks",
)