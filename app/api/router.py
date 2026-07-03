from fastapi import APIRouter

from app.api.v1.endpoints.health import (
    router as health_router,
)
from app.api.v1.endpoints import leads

from app.api.v1.endpoints.auth import (
    router as auth_router,
)
from app.api.v1.endpoints.users import (
    router as users_router,
)
from app.api.v1.endpoints.admin import router as admin_router
from app.api.v1.endpoints.ai_test import (
    router as ai_test_router,
)
from app.api.v1.endpoints.lead_scoring import (
    router as lead_scoring_router,
)
from app.api.v1.endpoints.celery_test import (
    router as celery_router,
)
from app.api.v1.endpoints import dashboard
from app.api.v1.endpoints import notifications
from app.api.v1.endpoints import audit_logs
from app.api.v1.endpoints import integrations
from app.api.v1.endpoints import knowledge_base
from app.api.v1.endpoints import widget

api_router = APIRouter()

api_router.include_router(
    health_router,
    tags=["Health"],
)

api_router.include_router(
    auth_router,
    prefix="/auth",
    tags=["Authentication"],
)
api_router.include_router(
    users_router,
    prefix="/users",
    tags=["Users"],
)
api_router.include_router(
    admin_router,
    prefix="/admin",
    tags=["Admin"],
)
api_router.include_router(
    leads.router,
    prefix="/leads",
    tags=["Leads"],
)
api_router.include_router(
    ai_test_router,
    prefix="/ai",
    tags=["AI"],
)
api_router.include_router(
    lead_scoring_router,
    prefix="/ai",
    tags=["AI"],
)
api_router.include_router(
    celery_router,
    prefix="/celery",
    tags=["Celery"],
)
api_router.include_router(
    dashboard.router,
    prefix="/dashboard",
    tags=["Dashboard"],
)
api_router.include_router(
    notifications.router,
    prefix="/notifications",
    tags=["Notifications"],
)
api_router.include_router(
    audit_logs.router,
    prefix="/audit-logs",
    tags=["Audit Logs"],
)
api_router.include_router(
    integrations.router,
    prefix="/integrations",
    tags=["Integrations"],
)
api_router.include_router(
    knowledge_base.router,
    prefix="/knowledge-base",
    tags=["Knowledge Base"],
)
api_router.include_router(
    widget.router,
    prefix="/widget",
    tags=["Widget"],
)
