from fastapi import APIRouter

from app.tasks.ai_tasks import test_task

router = APIRouter()


@router.get("/test")
def celery_test():

    task = test_task.delay()

    return {
        "task_id": task.id,
        "status": "Task Submitted",
    }