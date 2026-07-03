from uuid import UUID

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog


class AuditLogRepository:
    @staticmethod
    def create(db: Session, organization_id: UUID, user_id: UUID | None, action: str, entity_type: str | None = None, entity_id: UUID | None = None, description: str | None = None, metadata_json: dict | None = None):
        log = AuditLog(
            organization_id=organization_id,
            user_id=user_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            description=description,
            metadata_json=metadata_json,
        )
        db.add(log)
        db.commit()
        db.refresh(log)
        return log

    @staticmethod
    def list(db: Session, organization_id: UUID, action: str | None, entity_type: str | None, page: int, page_size: int):
        query = db.query(AuditLog).filter(AuditLog.organization_id == organization_id)
        if action:
            query = query.filter(AuditLog.action.ilike(f"%{action}%"))
        if entity_type:
            query = query.filter(AuditLog.entity_type == entity_type)
        total = query.with_entities(func.count(AuditLog.id)).scalar()
        items = (
            query.order_by(AuditLog.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return {"total": total, "page": page, "page_size": page_size, "items": items}
