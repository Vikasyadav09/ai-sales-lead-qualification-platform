from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database.dependencies import get_db
from app.core.security.dependencies import get_current_user
from app.models.user import User
from app.schemas.audit_log import AuditLogListResponse
from app.services.audit_log_service import AuditLogService

router = APIRouter()


@router.get("", response_model=AuditLogListResponse)
def list_audit_logs(
    action: str | None = None,
    entity_type: str | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return AuditLogService.list_logs(db, current_user, action, entity_type, page, page_size)
