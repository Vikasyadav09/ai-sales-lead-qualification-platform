from uuid import UUID

from sqlalchemy.orm import Session

from app.models.lead_document import LeadDocument


class LeadDocumentRepository:
    @staticmethod
    def create(db: Session, organization_id: UUID, lead_id: UUID, uploaded_by: UUID, filename: str, content_type: str | None, storage_path: str, file_size: int):
        document = LeadDocument(
            organization_id=organization_id,
            lead_id=lead_id,
            uploaded_by=uploaded_by,
            filename=filename,
            content_type=content_type,
            storage_path=storage_path,
            file_size=file_size,
        )
        db.add(document)
        db.commit()
        db.refresh(document)
        return document

    @staticmethod
    def list_by_lead(db: Session, organization_id: UUID, lead_id: UUID):
        return db.query(LeadDocument).filter(
            LeadDocument.organization_id == organization_id,
            LeadDocument.lead_id == lead_id,
            LeadDocument.is_deleted.is_(False),
        ).order_by(LeadDocument.created_at.desc()).all()

    @staticmethod
    def get(db: Session, organization_id: UUID, document_id: UUID):
        return db.query(LeadDocument).filter(
            LeadDocument.organization_id == organization_id,
            LeadDocument.id == document_id,
            LeadDocument.is_deleted.is_(False),
        ).first()

    @staticmethod
    def soft_delete(db: Session, document: LeadDocument):
        document.is_deleted = True
        db.commit()
