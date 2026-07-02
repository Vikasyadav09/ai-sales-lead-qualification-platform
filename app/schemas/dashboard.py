from pydantic import BaseModel


class DashboardStatsResponse(BaseModel):
    total_leads: int
    hot_leads: int
    warm_leads: int
    cold_leads: int
    average_score: float


class LeadsBySourceItem(BaseModel):
    source: str
    count: int


class LeadsByStatusItem(BaseModel):
    status: str
    count: int