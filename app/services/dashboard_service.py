from app.repositories.dashboard_repository import (
    DashboardRepository,
)


class DashboardService:

    @staticmethod
    def get_stats(
        db,
        current_user,
    ):
        return {
            "total_leads":
                DashboardRepository.total_leads(
                    db,
                    current_user.organization_id,
                ),
            "hot_leads":
                DashboardRepository.hot_leads(
                    db,
                    current_user.organization_id,
                ),
            "warm_leads":
                DashboardRepository.warm_leads(
                    db,
                    current_user.organization_id,
                ),
            "cold_leads":
                DashboardRepository.cold_leads(
                    db,
                    current_user.organization_id,
                ),
            "average_score":
                DashboardRepository.average_score(
                    db,
                    current_user.organization_id,
                ),
        }

    @staticmethod
    def get_leads_by_source(
        db,
        current_user,
    ):
        return DashboardRepository.get_leads_by_source(
            db,
            current_user.organization_id,
        )

    @staticmethod
    def get_leads_by_status(
        db,
        current_user,
    ):
        return DashboardRepository.get_leads_by_status(
            db,
            current_user.organization_id,
        )

    @staticmethod
    def recent_leads(
        db,
        current_user,
    ):
        return DashboardRepository.recent_leads(
            db,
            current_user.organization_id,
        )