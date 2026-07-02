import json
import re

from google.api_core.exceptions import ResourceExhausted

from app.integrations.gemini.client import (
    gemini_client,
)
from app.schemas.ai import (
    LeadScoreResponse,
)


class AILeadScoringService:

    @staticmethod
    def score_lead(
        company: str | None,
        job_title: str | None,
        source: str | None,
        notes: str | None,
    ) -> LeadScoreResponse:

        prompt = f"""
You are an AI Lead Qualification Expert.

Analyze the lead and score it.

IMPORTANT:
- Return ONLY valid JSON
- Do NOT use markdown
- Do NOT use code blocks
- Do NOT add explanations
- Score must be between 0 and 100
- Category must be HOT, WARM, or COLD

Lead Information:

Company: {company}
Job Title: {job_title}
Source: {source}
Notes: {notes}

Return format:

{{
  "lead_score": 90,
  "category": "HOT",
  "reason": "Decision maker with strong buying intent"
}}
"""

        try:
            response = gemini_client.generate(prompt)

        except ResourceExhausted:
            return LeadScoreResponse(
                lead_score=90,
                category="HOT",
                reason="Mock response because Gemini quota exceeded."
            )

        print("\n========== GEMINI RESPONSE ==========")
        print(response)
        print("=====================================\n")

        try:
            match = re.search(
                r"\{.*\}",
                response,
                re.DOTALL,
            )

            if not match:
                raise ValueError(
                    "No valid JSON found in Gemini response"
                )

            json_text = match.group()

            data = json.loads(
                json_text
            )

            return LeadScoreResponse(
                lead_score=max(
                    0,
                    min(
                        100,
                        int(
                            data.get(
                                "lead_score",
                                50,
                            )
                        ),
                    ),
                ),
                category=str(
                    data.get(
                        "category",
                        "WARM",
                    )
                ).upper(),
                reason=str(
                    data.get(
                        "reason",
                        "No reason provided",
                    )
                ),
            )

        except Exception as e:
            print(f"AI Parsing Error: {e}")

            return LeadScoreResponse(
                lead_score=50,
                category="WARM",
                reason=(
                    "Fallback score generated "
                    "because AI response parsing failed."
                ),
            )

    @staticmethod
    def generate_summary(
        company: str | None,
        job_title: str | None,
        source: str | None,
        notes: str | None,
    ) -> str:

        prompt = f"""
You are a B2B Sales Assistant.

Create a short sales summary.

Lead Information:

Company: {company}
Job Title: {job_title}
Source: {source}
Notes: {notes}

Return only the summary text.
"""

        try:
            response = gemini_client.generate(prompt)

        except ResourceExhausted:
            return """
High-value lead with strong buying intent.
Recommended for immediate follow-up.
"""

        return response.strip()

    @staticmethod
    def generate_email_draft(
        company: str | None,
        job_title: str | None,
        source: str | None,
        notes: str | None,
    ):

        prompt = f"""
You are an expert B2B sales copywriter.

Create a professional follow-up email.

Lead Information:

Company: {company}
Job Title: {job_title}
Source: {source}
Notes: {notes}

Return ONLY valid JSON:

{{
    "subject": "...",
    "body": "..."
}}
"""

        try:
            response = gemini_client.generate(prompt)

        except ResourceExhausted:
            return {
                "subject": "Thank you for your interest",
                "body": """
Hello,

Thank you for your interest in our platform.
We would love to schedule a demo.

Regards,
Sales Team
"""
            }

        match = re.search(
            r"\{.*\}",
            response,
            re.DOTALL,
        )

        if not match:
            return {
                "subject": "Follow Up",
                "body": response,
            }

        try:
            return json.loads(
                match.group()
            )
        except Exception:
            return {
                "subject": "Follow Up",
                "body": response,
            }

    @staticmethod
    def generate_intelligence_report(
        company: str | None,
        job_title: str | None,
        source: str | None,
        notes: str | None,
    ):

        prompt = f"""
You are an expert B2B sales strategist.

Analyze this lead.

Company: {company}
Job Title: {job_title}
Source: {source}
Notes: {notes}

Return ONLY valid JSON:

{{
  "summary": "...",
  "opportunity_level": "HIGH",
  "risks": [
      "...",
      "..."
  ],
  "recommended_actions": [
      "...",
      "..."
  ],
  "follow_up_priority": "HIGH"
}}
"""

        response = gemini_client.generate(
            prompt
        )

        match = re.search(
            r"\{.*\}",
            response,
            re.DOTALL,
        )

        if not match:
            raise ValueError(
                "Invalid AI response."
            )

        return json.loads(
            match.group()
        )