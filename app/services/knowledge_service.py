from fastapi import UploadFile

from app.repositories.knowledge_repository import KnowledgeRepository


class KnowledgeService:
    @staticmethod
    async def upload_document(db, current_user, file: UploadFile):
        document = KnowledgeRepository.create_document(
            db=db,
            organization_id=current_user.organization_id,
            uploaded_by=current_user.id,
            filename=file.filename or "document.pdf",
            content_type=file.content_type,
        )
        content = await file.read()
        text = content.decode("utf-8", errors="ignore") or f"Placeholder content for {document.filename}"
        chunks = [text[index:index + 800] for index in range(0, len(text), 800)] or [text]
        for index, chunk in enumerate(chunks[:20]):
            KnowledgeRepository.create_chunk(
                db=db,
                organization_id=current_user.organization_id,
                document_id=document.id,
                chunk_index=index,
                content=chunk,
            )
        return document

    @staticmethod
    def list_documents(db, current_user):
        return KnowledgeRepository.list_documents(db, current_user.organization_id)

    @staticmethod
    def search(db, current_user, query: str, limit: int = 5):
        matches = KnowledgeRepository.search(db, current_user.organization_id, query, limit)
        return [
            {
                "document_id": document.id,
                "filename": document.filename,
                "chunk": chunk.content,
                "score": 0.75,
            }
            for chunk, document in matches
        ]
