from app.repositories.audit_log_repository import AuditLogRepository


class AuditLogService:
    @staticmethod
    def record(db, current_user, action, entity_type=None, entity_id=None, description=None, metadata_json=None):
        return AuditLogRepository.create(
            db=db,
            organization_id=current_user.organization_id,
            user_id=current_user.id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            description=description,
            metadata_json=metadata_json,
        )

    @staticmethod
    def list_logs(db, current_user, action=None, entity_type=None, page=1, page_size=20):
        return AuditLogRepository.list(
            db=db,
            organization_id=current_user.organization_id,
            action=action,
            entity_type=entity_type,
            page=page,
            page_size=page_size,
        )
