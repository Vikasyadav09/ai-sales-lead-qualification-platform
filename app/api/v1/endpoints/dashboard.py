from fastapi import APIRouter
from fastapi import Depends

from app.core.database.dependencies import get_db
from app.core.security.dependencies import get_current_user

from app.services.dashboard_service import (
    DashboardService,
)

router = APIRouter()


@router.get("/stats")
def stats(
    db=Depends(get_db),
    current_user=Depends(get_current_user),
):
    return DashboardService.get_stats(
        db,
        current_user,
    )


@router.get("/sources")
def get_leads_by_source(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return DashboardService.get_leads_by_source(
        db,
        current_user,
    )


@router.get("/status")
def get_leads_by_status(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return DashboardService.get_leads_by_status(
        db,
        current_user,
    )


@router.get("/recent-leads")
def recent(
    db=Depends(get_db),
    current_user=Depends(get_current_user),
):
    return DashboardService.recent_leads(
        db,
        current_user,
    )