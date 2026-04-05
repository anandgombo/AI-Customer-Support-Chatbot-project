import requests
from django.conf import settings

FALLBACK_MESSAGE = (
    "Sorry, I’m unable to process your request right now. "
    "Please try again in a moment or contact support."
)

class AIServiceClient:
    @staticmethod
    def ask_chatbot(message: str):
        url = f"{settings.FASTAPI_BASE_URL}/chat"
        try:
            response = requests.post(
                url,
                json={"message": message},
                timeout=settings.FASTAPI_TIMEOUT
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException:
            return {
                "response": FALLBACK_MESSAGE,
                "confidence_score": 0.0,
                "source": "fallback",
                "matched_faq_id": None,
            }