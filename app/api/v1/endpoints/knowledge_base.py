from fastapi import APIRouter, Depends, File, Query, UploadFile
from sqlalchemy.orm import Session

from app.core.database.dependencies import get_db
from app.core.security.dependencies import get_current_user
from app.models.user import User
from app.schemas.knowledge_base import DocumentResponse, KnowledgeSearchResponse
from app.services.knowledge_service import KnowledgeService

router = APIRouter()


@router.post("/documents", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await KnowledgeService.upload_document(db, current_user, file)


@router.get("/documents", response_model=list[DocumentResponse])
def list_documents(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return KnowledgeService.list_documents(db, current_user)


@router.get("/search", response_model=list[KnowledgeSearchResponse])
def search_knowledge(
    q: str = Query(..., min_length=1),
    limit: int = Query(default=5, ge=1, le=20),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return KnowledgeService.search(db, current_user, q, limit)
