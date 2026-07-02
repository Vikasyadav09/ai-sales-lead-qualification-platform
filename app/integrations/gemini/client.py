import google.generativeai as genai

from app.core.config.settings import settings


class GeminiClient:

    def __init__(self):
        genai.configure(
            api_key=settings.gemini_api_key,
        )

        self.model = genai.GenerativeModel(
            settings.gemini_model,
        )

    def generate(
        self,
        prompt: str,
    ) -> str:

        response = self.model.generate_content(
            prompt,
        )

        return response.text


gemini_client = GeminiClient()