from uuid import UUID

from app.repositories.notification_repository import NotificationRepository


class NotificationService:
    @staticmethod
    def create(db, current_user, user_id: UUID, title: str, message: str | None = None, notification_type: str = "info"):
        return NotificationRepository.create(
            db=db,
            organization_id=current_user.organization_id,
            user_id=user_id,
            title=title,
            message=message,
            notification_type=notification_type,
        )

    @staticmethod
    def list_notifications(db, current_user, page: int = 1, page_size: int = 20):
        return NotificationRepository.list_for_user(
            db=db,
            organization_id=current_user.organization_id,
            user_id=current_user.id,
            page=page,
            page_size=page_size,
        )

    @staticmethod
    def unread_count(db, current_user):
        return NotificationRepository.unread_count(
            db=db,
            organization_id=current_user.organization_id,
            user_id=current_user.id,
        )

    @staticmethod
    def mark_read(db, current_user, notification_id: UUID):
        notification = NotificationRepository.mark_read(
            db=db,
            organization_id=current_user.organization_id,
            user_id=current_user.id,
            notification_id=notification_id,
        )
        if not notification:
            raise ValueError("Notification not found.")
        return notification
