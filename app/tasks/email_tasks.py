from app.core.celery_app import celery_app


@celery_app.task
def send_email():

    return "Email Task"