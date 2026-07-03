from app.repositories.widget_repository import WidgetRepository


class WidgetService:
    @staticmethod
    def create_session(db, payload):
        conversation = WidgetRepository.create_session(
            db=db,
            organization_id=payload.organization_id,
            visitor_id=payload.visitor_id,
        )
        WidgetRepository.add_event(db, conversation.id, "SESSION_STARTED")
        return conversation

    @staticmethod
    def identify(db, payload):
        conversation = WidgetRepository.get_session(db, payload.session_id)
        if not conversation:
            raise ValueError("Widget session not found.")
        conversation = WidgetRepository.identify(db, conversation, payload.email, payload.name)
        WidgetRepository.add_event(
            db,
            conversation.id,
            "VISITOR_IDENTIFIED",
            {"email": payload.email, "name": payload.name},
        )
        return conversation

    @staticmethod
    def message(db, payload):
        conversation = WidgetRepository.get_session(db, payload.session_id)
        if not conversation:
            raise ValueError("Widget session not found.")
        user_message = WidgetRepository.add_message(db, conversation.id, "visitor", payload.message)
        reply = "Thanks for reaching out. Our sales team will follow up shortly."
        bot_message = WidgetRepository.add_message(db, conversation.id, "assistant", reply)
        WidgetRepository.add_event(db, conversation.id, "MESSAGE_RECEIVED")
        return {"user_message": user_message, "bot_message": bot_message}
