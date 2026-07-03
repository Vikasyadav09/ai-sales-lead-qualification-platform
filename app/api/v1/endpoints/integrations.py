from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database.dependencies import get_db
from app.core.security.dependencies import get_current_user
from app.models.user import User
from app.schemas.integration import (
    IntegrationConnectRequest,
    IntegrationResponse,
    LeadCaptureSourceCreate,
    LeadCaptureSourceResponse,
)
from app.services.integration_service import IntegrationService

router = APIRouter()


@router.get("", response_model=list[IntegrationResponse])
def list_integrations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return IntegrationService.list_connections(db, current_user)


@router.post("/{provider}/connect", response_model=IntegrationResponse)
def connect_integration(
    provider: str,
    payload: IntegrationConnectRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return IntegrationService.connect(db, current_user, provider, payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{provider}/disconnect", response_model=IntegrationResponse)
def disconnect_integration(
    provider: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return IntegrationService.disconnect(db, current_user, provider)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/{provider}/sync")
def sync_integration(
    provider: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return IntegrationService.outbound_sync(db, current_user, provider)


@router.post("/{provider}/webhook")
def integration_webhook(provider: str, payload: dict, db: Session = Depends(get_db)):
    return IntegrationService.inbound_webhook(db, provider, payload)


@router.get("/lead-capture/sources", response_model=list[LeadCaptureSourceResponse])
def list_capture_sources(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return IntegrationService.list_capture_sources(db, current_user)


@router.post("/lead-capture/sources", response_model=LeadCaptureSourceResponse)
def create_capture_source(
    payload: LeadCaptureSourceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return IntegrationService.create_capture_source(db, current_user, payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
