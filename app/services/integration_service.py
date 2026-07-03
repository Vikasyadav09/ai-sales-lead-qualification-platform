from app.repositories.integration_repository import IntegrationRepository


class IntegrationService:
    CRM_PROVIDERS = {"hubspot", "salesforce"}
    CAPTURE_PROVIDERS = {"facebook", "linkedin", "google", "website_widget"}

    @staticmethod
    def list_connections(db, current_user):
        return IntegrationRepository.list_connections(db, current_user.organization_id)

    @classmethod
    def connect(cls, db, current_user, provider, payload):
        if provider not in cls.CRM_PROVIDERS:
            raise ValueError("Unsupported CRM provider.")
        return IntegrationRepository.upsert_connection(
            db=db,
            organization_id=current_user.organization_id,
            provider=provider,
            field_mapping=payload.field_mapping,
        )

    @classmethod
    def disconnect(cls, db, current_user, provider):
        connection = IntegrationRepository.disconnect(db, current_user.organization_id, provider)
        if not connection:
            raise ValueError("Integration connection not found.")
        return connection

    @staticmethod
    def outbound_sync(db, current_user, provider):
        return {"provider": provider, "status": "queued", "message": "Mock outbound sync queued."}

    @staticmethod
    def inbound_webhook(db, provider, payload):
        return {"provider": provider, "status": "accepted", "payload": payload}

    @classmethod
    def create_capture_source(cls, db, current_user, payload):
        if payload.provider not in cls.CAPTURE_PROVIDERS:
            raise ValueError("Unsupported lead capture provider.")
        return IntegrationRepository.create_capture_source(
            db=db,
            organization_id=current_user.organization_id,
            provider=payload.provider,
            name=payload.name,
            config=payload.config,
        )

    @staticmethod
    def list_capture_sources(db, current_user):
        return IntegrationRepository.list_capture_sources(db, current_user.organization_id)
