from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.repositories.lead_document_repository import LeadDocumentRepository
from app.repositories.lead_repository import LeadRepository
from app.services.audit_log_service import AuditLogService


UPLOAD_ROOT = Path("uploads/lead_documents")


class LeadDocumentService:
    @staticmethod
    async def upload(db, current_user, lead_id, file: UploadFile):
        lead = LeadRepository.get_by_id(db, lead_id, current_user.organization_id)
        if not lead:
            raise ValueError("Lead not found.")
        UPLOAD_ROOT.mkdir(parents=True, exist_ok=True)
        content = await file.read()
        storage_name = f"{uuid4()}-{file.filename}"
        storage_path = UPLOAD_ROOT / storage_name
        storage_path.write_bytes(content)
        document = LeadDocumentRepository.create(
            db=db,
            organization_id=current_user.organization_id,
            lead_id=lead.id,
            uploaded_by=current_user.id,
            filename=file.filename or storage_name,
            content_type=file.content_type,
            storage_path=str(storage_path),
            file_size=len(content),
        )
        AuditLogService.record(
            db=db,
            current_user=current_user,
            action="FILE_UPLOADED",
            entity_type="Lead",
            entity_id=lead.id,
            description=f"Uploaded {document.filename}.",
        )
        return document

    @staticmethod
    def list_documents(db, current_user, lead_id):
        return LeadDocumentRepository.list_by_lead(db, current_user.organization_id, lead_id)

    @staticmethod
    def get_download(db, current_user, document_id):
        document = LeadDocumentRepository.get(db, current_user.organization_id, document_id)
        if not document:
            raise ValueError("Document not found.")
        return document

    @staticmethod
    def delete(db, current_user, document_id):
        document = LeadDocumentRepository.get(db, current_user.organization_id, document_id)
        if not document:
            raise ValueError("Document not found.")
        LeadDocumentRepository.soft_delete(db, document)
        return {"message": "Document deleted successfully."}
