from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:

    @staticmethod
    def get_by_email(
        db: Session,
        email: str,
    ) -> User | None:
        statement = select(User).where(
            User.email == email,
            User.is_deleted.is_(False),
        )

        return db.execute(
            statement,
        ).scalar_one_or_none()

    @staticmethod
    def get_by_id(
        db: Session,
        user_id: UUID,
    ) -> User | None:
        statement = select(User).where(
            User.id == user_id,
            User.is_deleted.is_(False),
        )

        return db.execute(
            statement,
        ).scalar_one_or_none()

    @staticmethod
    def create(
        db: Session,
        user: User,
    ) -> User:
        db.add(user)

        db.commit()

        db.refresh(user)

        return user
    


    @staticmethod
    def get_users_by_organization(
        db,
        organization_id: UUID,
    ):  
        return (
            db.query(User)
            .filter(
                User.organization_id == organization_id,
                User.is_deleted.is_(False),
            )
            .all()
        )    
    @staticmethod
    def get_active_user_by_id(
        db,
        user_id: UUID,
        organization_id: UUID,
    ):
        return (
            db.query(User)
            .filter(
                User.id == user_id,
                User.organization_id == organization_id,
                User.is_active.is_(True),
                User.is_deleted.is_(False),
            )
            .first()
        )    
   