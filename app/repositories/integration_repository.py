from uuid import UUID

from sqlalchemy.orm import Session

from app.models.integration import IntegrationConnection, LeadCaptureSource


class IntegrationRepository:
    @staticmethod
    def list_connections(db: Session, organization_id: UUID):
        return db.query(IntegrationConnection).filter(
            IntegrationConnection.organization_id == organization_id,
        ).order_by(IntegrationConnection.provider.asc()).all()

    @staticmethod
    def upsert_connection(db: Session, organization_id: UUID, provider: str, field_mapping: dict | None):
        connection = db.query(IntegrationConnection).filter(
            IntegrationConnection.organization_id == organization_id,
            IntegrationConnection.provider == provider,
        ).first()
        if not connection:
            connection = IntegrationConnection(
                organization_id=organization_id,
                provider=provider,
            )
            db.add(connection)
        connection.status = "connected"
        connection.is_active = True
        connection.field_mapping = field_mapping or {}
        connection.access_token_encrypted = "mock-access-token"
        connection.refresh_token_encrypted = "mock-refresh-token"
        db.commit()
        db.refresh(connection)
        return connection

    @staticmethod
    def disconnect(db: Session, organization_id: UUID, provider: str):
        connection = db.query(IntegrationConnection).filter(
            IntegrationConnection.organization_id == organization_id,
            IntegrationConnection.provider == provider,
        ).first()
        if not connection:
            return None
        connection.status = "disconnected"
        connection.is_active = False
        db.commit()
        db.refresh(connection)
        return connection

    @staticmethod
    def create_capture_source(db: Session, organization_id: UUID, provider: str, name: str, config: dict | None):
        source = LeadCaptureSource(
            organization_id=organization_id,
            provider=provider,
            name=name,
            config=config or {},
        )
        db.add(source)
        db.commit()
        db.refresh(source)
        return source

    @staticmethod
    def list_capture_sources(db: Session, organization_id: UUID):
        return db.query(LeadCaptureSource).filter(
            LeadCaptureSource.organization_id == organization_id,
        ).order_by(LeadCaptureSource.created_at.desc()).all()
