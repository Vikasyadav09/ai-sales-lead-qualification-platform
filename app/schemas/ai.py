from pydantic import BaseModel


class LeadScoreResponse(BaseModel):
    lead_score: int
    category: str
    reason: str
class LeadSummaryResponse(BaseModel):
    summary: str   

class EmailDraftResponse(BaseModel):
    subject: str
    body: str 
class LeadIntelligenceResponse(BaseModel):
    summary: str
    opportunity_level: str
    risks: list[str]
    recommended_actions: list[str]
    follow_up_priority: str        