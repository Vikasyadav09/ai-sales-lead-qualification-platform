from sqlalchemy.orm import Session

from app.core.security.hashing import (
    get_password_hash,
    verify_password,
)
from app.core.security.jwt import create_access_token

from app.models.user import User

from app.repositories.user_repository import UserRepository

from app.schemas.user import UserCreate
from app.schemas.auth import TokenResponse
from app.repositories.audit_log_repository import AuditLogRepository


class AuthService:

    @staticmethod
    def register_user(
        db: Session,
        user_data: UserCreate,
    ):
        existing_user = UserRepository.get_by_email(
            db,
            user_data.email,
        )

        if existing_user:
            raise ValueError(
                "User already exists"
            )

        user = User(
            organization_id=user_data.organization_id,
            role_id=user_data.role_id,
            email=user_data.email,
            full_name=user_data.full_name,
            password_hash=get_password_hash(
                user_data.password
            ),
            is_active=True,
        )

        return UserRepository.create(
            db,
            user,
        )

    @staticmethod
    def login_user(
        db: Session,
        email: str,
        password: str,
    ) -> TokenResponse:

        user = UserRepository.get_by_email(
            db,
            email,
        )

        if not user:
            raise ValueError(
                "Invalid email or password"
            )

        if not user.is_active:
            raise ValueError(
                "User account is inactive"
            )

        if not verify_password(
            password,
            user.password_hash,
        ):
            raise ValueError(
                "Invalid email or password"
            )

        access_token = create_access_token(
            {
                "sub": str(user.email),
                "user_id": str(user.id),
                "organization_id": str(
                    user.organization_id
                ),
                "role_id": str(user.role_id),
            }
        )

        AuditLogRepository.create(
            db=db,
            organization_id=user.organization_id,
            user_id=user.id,
            action="LOGIN",
            entity_type="User",
            entity_id=user.id,
            description="User logged in.",
        )

        return TokenResponse(
            access_token=access_token,
        )
