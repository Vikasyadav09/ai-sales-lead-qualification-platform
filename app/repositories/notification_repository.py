from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.notification import Notification


class NotificationRepository:
    @staticmethod
    def create(db: Session, organization_id: UUID, user_id: UUID, title: str, message: str | None, notification_type: str):
        notification = Notification(
            organization_id=organization_id,
            user_id=user_id,
            title=title,
            message=message,
            notification_type=notification_type,
        )
        db.add(notification)
        db.commit()
        db.refresh(notification)
        return notification

    @staticmethod
    def list_for_user(db: Session, organization_id: UUID, user_id: UUID, page: int, page_size: int):
        query = db.query(Notification).filter(
            Notification.organization_id == organization_id,
            Notification.user_id == user_id,
        )
        total = query.with_entities(func.count(Notification.id)).scalar()
        items = (
            query.order_by(Notification.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return {"total": total, "page": page, "page_size": page_size, "items": items}

    @staticmethod
    def unread_count(db: Session, organization_id: UUID, user_id: UUID) -> int:
        return db.query(Notification).filter(
            Notification.organization_id == organization_id,
            Notification.user_id == user_id,
            Notification.is_read.is_(False),
        ).count()

    @staticmethod
    def mark_read(db: Session, organization_id: UUID, user_id: UUID, notification_id: UUID):
        notification = db.query(Notification).filter(
            Notification.id == notification_id,
            Notification.organization_id == organization_id,
            Notification.user_id == user_id,
        ).first()
        if not notification:
            return None
        notification.is_read = True
        notification.read_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(notification)
        return notification
