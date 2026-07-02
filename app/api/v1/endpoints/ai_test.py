from fastapi import APIRouter

from app.integrations.gemini.client import (
    gemini_client,
)

router = APIRouter()


@router.get("/gemini-test")
def gemini_test():

    result = gemini_client.generate(
        "Reply only with: Gemini Connected"
    )

    return {
        "response": result
    }