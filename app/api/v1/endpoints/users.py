from fastapi import APIRouter
from fastapi import Depends

from app.core.security.dependencies import (
    get_current_user,
)

from app.models.user import User
from app.schemas.user import UserResponse
from app.repositories.user_repository import UserRepository
from sqlalchemy.orm import Session
from app.core.database.dependencies import get_db

router = APIRouter()


@router.get(
    "/me",
    response_model=UserResponse,
)
def get_me(
    current_user: User = Depends(
        get_current_user,
    ),
):
    return current_user

@router.get("/organization-users")
def get_organization_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    users = UserRepository.get_users_by_organization(
        db,
        current_user.organization_id,
    )

    return [
        {
            "id": str(user.id),
            "email": user.email,
            "full_name": user.full_name,
            "organization_id": str(user.organization_id),
        }
        for user in users
    ]    