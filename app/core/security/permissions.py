from fastapi import Depends
from fastapi import HTTPException
from fastapi import status

from app.core.security.dependencies import get_current_user
from app.models.user import User


def require_roles(
    allowed_roles: list[str],
):
    def role_checker(
        current_user: User = Depends(get_current_user),
    ):
        user_role = current_user.role.name

        if user_role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action.",
            )

        return current_user

    return role_checker