from app.models.user import User


def get_organization_id(
    current_user: User,
):
    return current_user.organization_id