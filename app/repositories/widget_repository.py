from uuid import UUID

from sqlalchemy.orm import Session

from app.models.widget import WidgetConversation, WidgetEvent, WidgetMessage


class WidgetRepository:
    @staticmethod
    def create_session(db: Session, organization_id: UUID, visitor_id: str):
        conversation = WidgetConversation(
            organization_id=organization_id,
            visitor_id=visitor_id,
        )
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        return conversation

    @staticmethod
    def get_session(db: Session, session_id: UUID):
        return db.query(WidgetConversation).filter(
            WidgetConversation.id == session_id,
        ).first()

    @staticmethod
    def identify(db: Session, conversation: WidgetConversation, email: str | None, name: str | None):
        conversation.visitor_email = email
        conversation.visitor_name = name
        db.commit()
        db.refresh(conversation)
        return conversation

    @staticmethod
    def add_message(db: Session, conversation_id: UUID, sender: str, message: str):
        widget_message = WidgetMessage(
            conversation_id=conversation_id,
            sender=sender,
            message=message,
        )
        db.add(widget_message)
        db.commit()
        db.refresh(widget_message)
        return widget_message

    @staticmethod
    def add_event(db: Session, conversation_id: UUID, event_type: str, payload: dict | None = None):
        event = WidgetEvent(
            conversation_id=conversation_id,
            event_type=event_type,
            payload=payload or {},
        )
        db.add(event)
        db.commit()
        db.refresh(event)
        return event
