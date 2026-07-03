from uuid import UUID

from sqlalchemy.orm import Session

from app.models.knowledge_base import Document, KnowledgeChunk


class KnowledgeRepository:
    @staticmethod
    def create_document(db: Session, organization_id: UUID, uploaded_by: UUID, filename: str, content_type: str | None):
        document = Document(
            organization_id=organization_id,
            uploaded_by=uploaded_by,
            filename=filename,
            content_type=content_type,
        )
        db.add(document)
        db.commit()
        db.refresh(document)
        return document

    @staticmethod
    def create_chunk(db: Session, organization_id: UUID, document_id: UUID, chunk_index: int, content: str):
        chunk = KnowledgeChunk(
            organization_id=organization_id,
            document_id=document_id,
            chunk_index=chunk_index,
            content=content,
            embedding_placeholder={"provider": "placeholder", "version": 1},
        )
        db.add(chunk)
        db.commit()
        db.refresh(chunk)
        return chunk

    @staticmethod
    def list_documents(db: Session, organization_id: UUID):
        return db.query(Document).filter(
            Document.organization_id == organization_id,
        ).order_by(Document.created_at.desc()).all()

    @staticmethod
    def search(db: Session, organization_id: UUID, query: str, limit: int):
        return db.query(KnowledgeChunk, Document).join(Document).filter(
            KnowledgeChunk.organization_id == organization_id,
            KnowledgeChunk.content.ilike(f"%{query}%"),
        ).limit(limit).all()
