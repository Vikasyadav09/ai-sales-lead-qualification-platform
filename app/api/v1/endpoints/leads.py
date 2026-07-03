from uuid import UUID

from fastapi import APIRouter
from fastapi import File
from fastapi import UploadFile
from fastapi import Depends
from fastapi import HTTPException
from fastapi import Query
from fastapi.responses import StreamingResponse
from fastapi import status
from fastapi.responses import FileResponse
import io
from sqlalchemy.orm import Session

from app.core.database.dependencies import get_db
from app.core.security.dependencies import get_current_user

from app.models.enums import LeadStatus
from app.models.user import User

from app.schemas.lead import (
    LeadCreate,
    LeadFilter,
    LeadListResponse,
    LeadResponse,
    LeadUpdate,
)
from app.schemas.ai import (
    LeadSummaryResponse,
)
from app.schemas.ai import (
    EmailDraftResponse,
)
from app.schemas.ai import (
    LeadIntelligenceResponse,
)

from app.services.lead_service import LeadService
from app.schemas.lead_status import LeadStatusUpdate
from app.schemas.lead_assignment import (
    LeadAssignRequest,
)
from app.schemas.lead_note import (
    LeadNoteCreate,
    LeadNoteResponse,
)
from app.schemas.lead_activity import (
    LeadActivityResponse,
)
from app.schemas.email import SendLeadEmailRequest, EmailHistoryResponse
from app.schemas.lead_document import LeadDocumentResponse
from app.services.email_service import EmailService
from app.services.lead_document_service import LeadDocumentService
from app.services.lead_import_export_service import LeadImportExportService

router = APIRouter()


@router.post(
    "",
    response_model=LeadResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_lead(
    lead: LeadCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return LeadService.create_lead(
            db=db,
            current_user=current_user,
            lead_data=lead,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e),
        )


@router.get(
    "",
    response_model=LeadListResponse,
)
def list_leads(
    status_filter: LeadStatus | None = Query(
        default=None,
        alias="status",
    ),
    assigned_to: UUID | None = None,
    company: str | None = None,
    search: str | None = None,
    page: int = Query(
        default=1,
        ge=1,
    ),
    page_size: int = Query(
        default=20,
        ge=1,
        le=100,
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    filters = LeadFilter(
        status=status_filter,
        assigned_to=assigned_to,
        company=company,
        search=search,
        page=page,
        page_size=page_size,
    )

    return LeadService.list_leads(
        db=db,
        current_user=current_user,
        filters=filters,
    )


@router.post("/import")
async def import_leads(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        content = await file.read()
        return LeadImportExportService.import_csv(
            db=db,
            current_user=current_user,
            content=content,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/export")
def export_leads(
    status_filter: LeadStatus | None = Query(default=None, alias="status"),
    assigned_to: UUID | None = None,
    company: str | None = None,
    search: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    filters = LeadFilter(
        status=status_filter,
        assigned_to=assigned_to,
        company=company,
        search=search,
        page=1,
        page_size=100,
    )
    csv_data = LeadImportExportService.export_csv(db, current_user, filters)
    return StreamingResponse(
        io.StringIO(csv_data),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=leads.csv"},
    )


@router.get(
    "/{lead_id}",
    response_model=LeadResponse,
)
def get_lead(
    lead_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return LeadService.get_lead(
            db=db,
            current_user=current_user,
            lead_id=lead_id,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )


@router.put(
    "/{lead_id}",
    response_model=LeadResponse,
)
def update_lead(
    lead_id: UUID,
    lead_data: LeadUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return LeadService.update_lead(
            db=db,
            current_user=current_user,
            lead_id=lead_id,
            lead_data=lead_data,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e),
        )


@router.delete(
    "/{lead_id}",
)
def delete_lead(
    lead_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return LeadService.delete_lead(
            db=db,
            current_user=current_user,
            lead_id=lead_id,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e),
        )
@router.post(
    "/{lead_id}/rescore",
    response_model=LeadResponse,
)
def rescore_lead(
    lead_id: UUID,
    db: Session = Depends(get_db),
    current_user=Depends(
        get_current_user,
    ),
):

    try:

        return LeadService.rescore_lead(
            db=db,
            current_user=current_user,
            lead_id=lead_id,
        )

    except ValueError as e:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )        
@router.post(
    "/{lead_id}/summary",
    response_model=LeadSummaryResponse,
)
def generate_summary(
    lead_id: UUID,
    db: Session = Depends(get_db),
    current_user=Depends(
        get_current_user,
    ),
):

    try:

        return LeadService.generate_lead_summary(
            db=db,
            current_user=current_user,
            lead_id=lead_id,
        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e),
        )   
@router.post(
    "/{lead_id}/email-draft",
    response_model=EmailDraftResponse,
)
def email_draft(
    lead_id: UUID,
    db: Session = Depends(get_db),
    current_user=Depends(
        get_current_user,
    ),
):

    try:

        return LeadService.generate_email_draft(
            db=db,
            current_user=current_user,
            lead_id=lead_id,
        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e),
        )      
@router.post(
    "/{lead_id}/intelligence",
    response_model=LeadIntelligenceResponse,
)
def intelligence_report(
    lead_id: UUID,
    db: Session = Depends(get_db),
    current_user=Depends(
        get_current_user,
    ),
):

    try:

        return LeadService.generate_intelligence_report(
            db=db,
            current_user=current_user,
            lead_id=lead_id,
        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e),
        )          
@router.patch(
    "/{lead_id}/status",
    response_model=LeadResponse,
)
def update_status(
    lead_id: UUID,
    status_data: LeadStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        get_current_user,
    ),
):
    try:
        return LeadService.update_lead_status(
            db=db,
            current_user=current_user,
            lead_id=lead_id,
            status=status_data.status,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )
@router.patch(
    "/{lead_id}/assign",
    response_model=LeadResponse,
)
def assign_lead(
    lead_id: UUID,
    payload: LeadAssignRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        get_current_user,
    ),
):
    try:
        return LeadService.assign_lead(
            db=db,
            current_user=current_user,
            lead_id=lead_id,
            assigned_to=payload.assigned_to,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )  
@router.post(
    "/{lead_id}/notes",
    response_model=LeadNoteResponse,
)
def add_note(
    lead_id: UUID,
    note: LeadNoteCreate,
    db: Session = Depends(get_db),
    current_user=Depends(
        get_current_user,
    ),
):
    return LeadService.add_note(
        db=db,
        current_user=current_user,
        lead_id=lead_id,
        note_data=note,
    )    
@router.get(
    "/{lead_id}/notes",
    response_model=list[LeadNoteResponse],
)
def get_notes(
    lead_id: UUID,
    db: Session = Depends(get_db),
    current_user=Depends(
        get_current_user,
    ),
):
    return LeadService.get_notes(
        db=db,
        current_user=current_user,
        lead_id=lead_id,
    )              
@router.get(
    "/{lead_id}/timeline",
    response_model=list[LeadActivityResponse],
)
def lead_timeline(
    lead_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        get_current_user,
    ),
):
    return LeadService.get_lead_timeline(
        db=db,
        current_user=current_user,
        lead_id=lead_id,
    )    


@router.post(
    "/{lead_id}/emails",
    response_model=EmailHistoryResponse,
)
def send_lead_email(
    lead_id: UUID,
    payload: SendLeadEmailRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return EmailService.send_lead_email(db, current_user, lead_id, payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get(
    "/{lead_id}/emails",
    response_model=list[EmailHistoryResponse],
)
def get_lead_email_history(
    lead_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return EmailService.history(db, current_user, lead_id)


@router.post(
    "/{lead_id}/documents",
    response_model=LeadDocumentResponse,
)
async def upload_lead_document(
    lead_id: UUID,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return await LeadDocumentService.upload(db, current_user, lead_id, file)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get(
    "/{lead_id}/documents",
    response_model=list[LeadDocumentResponse],
)
def get_lead_documents(
    lead_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return LeadDocumentService.list_documents(db, current_user, lead_id)


@router.get("/documents/{document_id}/download")
def download_lead_document(
    document_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        document = LeadDocumentService.get_download(db, current_user, document_id)
        return FileResponse(
            path=document.storage_path,
            filename=document.filename,
            media_type=document.content_type,
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/documents/{document_id}")
def delete_lead_document(
    document_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return LeadDocumentService.delete(db, current_user, document_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
