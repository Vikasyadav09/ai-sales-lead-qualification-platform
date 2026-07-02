from app.core.celery_app import celery_app


@celery_app.task(
    name="send_notification",
    queue="notification_queue",
)
def send_notification():
    return "Notification Task"