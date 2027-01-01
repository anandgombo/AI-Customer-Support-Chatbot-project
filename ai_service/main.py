import json
import os
import logging
from pathlib import Path

import requests
from fastapi import FastAPI

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"

if load_dotenv:
    load_dotenv(dotenv_path=ENV_PATH)

print("BASE_DIR =", BASE_DIR)
print("ENV_PATH =", ENV_PATH)
print("ENV EXISTS =", ENV_PATH.exists())
print("OPENAI_API_KEY =", "YES" if os.getenv("OPENAI_API_KEY") else "NO")

from schemas import ChatRequest, ChatResponse
from preprocessing import clean_text
from embedding import get_embedding, get_best_match
from response_generator import generate_ai_response

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="AI Customer Support Chatbot Service")

DJANGO_FAQ_API = os.getenv("DJANGO_FAQ_API", "http://127.0.0.1:8000/api/faqs/")
FAQ_SIMILARITY_THRESHOLD = float(os.getenv("FAQ_SIMILARITY_THRESHOLD", "0.70"))

faq_cache = []


def load_bundled_faqs():
    path = Path(__file__).resolve().parent / "faqs.json"
    if not path.exists():
        return []
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except Exception:
        logger.exception("Could not read bundled faqs.json")
        return []


def refresh_faq_cache():
    global faq_cache
    faq_cache = []

    try:
        response = requests.get(DJANGO_FAQ_API, timeout=10)
        response.raise_for_status()
        faq_data = response.json()
    except Exception as exc:
        logger.warning("Django FAQ API unreachable (%s); using bundled faqs.json", exc)
        faq_data = load_bundled_faqs()

    for index, faq in enumerate(faq_data or [], start=1):
        question = clean_text(faq.get("question", ""))
        if not question:
            continue

        embedding = get_embedding(question)

        faq_cache.append({
            "id": faq.get("id", index),
            "question": faq["question"],
            "answer": faq["answer"],
            "embedding": embedding.tolist() if hasattr(embedding, "tolist") else list(embedding),
        })

    logger.info("FAQ cache loaded successfully. Total FAQs: %s", len(faq_cache))


@app.on_event("startup")
def startup_event():
    logger.info("OPENAI_API_KEY loaded: %s", "YES" if os.getenv("OPENAI_API_KEY") else "NO")
    refresh_faq_cache()


@app.get("/")
def root():
    return {
        "message": "AI service is running",
        "faq_count": len(faq_cache)
    }


@app.post("/refresh-faqs")
def refresh_faqs():
    refresh_faq_cache()
    return {
        "message": "FAQ cache refreshed",
        "count": len(faq_cache)
    }


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        user_message = request.message.strip()

        if not user_message:
            return ChatResponse(
                response="Please enter a valid message.",
                confidence_score=0.0,
                source="fallback",
                matched_faq_id=None
            )

        cleaned_message = clean_text(user_message)

        matched_faq, confidence = get_best_match(
            cleaned_message,
            faq_cache,
            threshold=FAQ_SIMILARITY_THRESHOLD
        )

        if matched_faq:
            return ChatResponse(
                response=matched_faq["answer"],
                confidence_score=round(confidence, 4),
                source="faq",
                matched_faq_id=matched_faq["id"]
            )

        ai_response = generate_ai_response(user_message)

        return ChatResponse(
            response=ai_response,
            confidence_score=round(confidence, 4),
            source="ai",
            matched_faq_id=None
        )

    except Exception as exc:
        logger.exception("Chat processing failed: %s", exc)
        return ChatResponse(
            response="Sorry, something went wrong while processing your request.",
            confidence_score=0.0,
            source="error",
            matched_faq_id=None
        )