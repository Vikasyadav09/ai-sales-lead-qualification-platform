from fastapi import APIRouter
from fastapi import Depends

from app.core.security.permissions import require_roles
from app.models.user import User

router = APIRouter()


@router.get("/dashboard")
def admin_dashboard(
    current_user: User = Depends(
        require_roles(["Admin"]),
    ),
):
    return {
        "message": "Welcome Admin",
        "email": current_user.email,
        "role": current_user.role.name,
    }

@router.get("/manager-dashboard")
def manager_dashboard(
    current_user: User = Depends(
        require_roles(
            ["Admin", "Manager"],
        ),
    ),
):
    return {
        "message": "Manager Access Granted",
        "email": current_user.email,
        "role": current_user.role.name,
    }
@router.get("/sales-dashboard")
def sales_dashboard(
    current_user: User = Depends(
        require_roles(
            ["Admin", "Manager", "Sales Rep"],
        ),
    ),
):
    return {
        "message": "Sales Access Granted",
        "email": current_user.email,
        "role": current_user.role.name,
    }        