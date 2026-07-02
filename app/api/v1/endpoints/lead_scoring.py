from fastapi import APIRouter

from app.services.ai_scoring_service import (
    AILeadScoringService,
)

router = APIRouter()


@router.get("/score-test")
def score_test():

    result = AILeadScoringService.score_lead(
        company="Google",
        job_title="CTO",
        source="Website",
        notes="Interested in enterprise plan",
    )

    return result