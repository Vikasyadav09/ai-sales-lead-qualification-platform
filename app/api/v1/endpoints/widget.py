from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database.dependencies import get_db
from app.schemas.widget import (
    WidgetChatResponse,
    WidgetIdentifyRequest,
    WidgetMessageCreate,
    WidgetSessionCreate,
    WidgetSessionResponse,
)
from app.services.widget_service import WidgetService

router = APIRouter()


@router.post("/session", response_model=WidgetSessionResponse)
def create_widget_session(payload: WidgetSessionCreate, db: Session = Depends(get_db)):
    return WidgetService.create_session(db, payload)


@router.post("/identify", response_model=WidgetSessionResponse)
def identify_widget_visitor(payload: WidgetIdentifyRequest, db: Session = Depends(get_db)):
    try:
        return WidgetService.identify(db, payload)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/message", response_model=WidgetChatResponse)
def send_widget_message(payload: WidgetMessageCreate, db: Session = Depends(get_db)):
    try:
        return WidgetService.message(db, payload)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
