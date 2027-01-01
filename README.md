# AI Customer Support Chatbot

**Live demo:** [chatbot-z3rd.onrender.com](https://chatbot-z3rd.onrender.com)

**API docs:** [chatbot-ai-7a34.onrender.com/docs](https://chatbot-ai-7a34.onrender.com/docs)

> Hosted on Render's free plan — the first load after a period of inactivity can take 30–60 seconds to wake up.


An AI-powered customer support chatbot built with a **Django REST backend** and a **FastAPI AI microservice**.

Instead of guessing at every message, the chatbot first tries to answer from your FAQ knowledge base using **semantic similarity** (sentence-transformers + cosine similarity). Only when no FAQ is close enough does it fall back to an **OpenAI chat model** for a free-form reply. Every conversation is stored in Django, tagged with the source (`faq`, `ai`, `fallback`, `error`) and a confidence score.

## How it works

```
Browser (chat page)
      |
      v
Django (backend/)  --DRF-->  ChatHistory / FAQ  (SQLite or PostgreSQL)
      |
      |  POST /chat  (FASTAPI_BASE_URL)
      v
FastAPI AI service (ai_service/)
      |-- clean text -> embed (all-MiniLM-L6-v2) -> cosine similarity vs cached FAQs
      |-- best match >= FAQ_SIMILARITY_THRESHOLD (0.70)  -> return FAQ answer
      |-- otherwise                                       -> OpenAI chat completion (OPENAI_MODEL)
```

## Features

- **FAQ matching** with `sentence-transformers` (`all-MiniLM-L6-v2`), cosine similarity and a configurable threshold (`FAQ_SIMILARITY_THRESHOLD`, default `0.70`)
- **OpenAI fallback** for questions that do not match any FAQ (`OPENAI_MODEL`, default `gpt-4o-mini`)
- **Chat history** stored per session (`ChatHistory` model with source + confidence score)
- **FAQ management** in Django admin (`FAQ` model: question, answer, category, active flag)
- **FAQ cache refresh** – the AI service loads active FAQs from Django at startup and on `POST /refresh-faqs`
- **Graceful degradation** – if the AI service is down, the Django API returns a polite fallback message instead of an error
- **Session-based chat page** served by Django (`backend/templates/chat.html`)

## Tech stack

| Layer | Technology |
|---|---|
| Backend API | Django 5, Django REST Framework |
| AI service | FastAPI, Uvicorn, Pydantic |
| Embeddings | sentence-transformers, scikit-learn, NumPy |
| LLM fallback | OpenAI Python SDK |
| Database | SQLite (default) or PostgreSQL (`USE_POSTGRES=True`) |

## Project structure

```
AI-Customer-Support-Chatbot-project/
├── backend/                 Django project
│   ├── config/              settings, root urls
│   ├── chatbot/             FAQ + ChatHistory models, serializers, views, API, AIServiceClient
│   └── templates/chat.html  chat UI
├── ai_service/              FastAPI AI microservice
│   ├── main.py              /chat, /refresh-faqs, startup FAQ cache
│   ├── embedding.py         model loading, cosine similarity, best match
│   ├── preprocessing.py     text cleaning
│   ├── response_generator.py  OpenAI fallback
│   └── schemas.py           request/response models
├── requirements.txt
└── .env.example
```

## Getting started

### 1. Install dependencies

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

```powershell
copy .env.example .env
```

Edit `.env`:

| Variable | Description | Default |
|---|---|---|
| `SECRET_KEY` | Django secret key | – |
| `DEBUG` | Django debug mode | `True` |
| `ALLOWED_HOSTS` | Comma-separated hosts | `127.0.0.1,localhost` |
| `USE_POSTGRES` | Use PostgreSQL instead of SQLite | `False` |
| `FASTAPI_BASE_URL` | AI service URL used by Django | `http://127.0.0.1:8001` |
| `FASTAPI_TIMEOUT` | Request timeout in seconds | `15` |
| `DJANGO_FAQ_API` | FAQ endpoint the AI service reads | `http://127.0.0.1:8000/api/faqs/` |
| `FAQ_SIMILARITY_THRESHOLD` | Minimum similarity to accept an FAQ match | `0.70` |
| `OPENAI_API_KEY` | OpenAI API key (required for AI fallback) | – |
| `OPENAI_MODEL` | Chat model for fallback answers | `gpt-4o-mini` |

### 3. Run the Django backend

```powershell
cd backend
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/ — the chat page.

Optional: create a superuser (`python manage.py createsuperuser`) and add FAQs in Django admin at `/admin/`.

### 4. Run the FastAPI AI service (second terminal)

```powershell
cd ai_service
uvicorn main:app --host 127.0.0.1 --port 8001 --reload
```

The first start downloads the `all-MiniLM-L6-v2` model. `GET http://127.0.0.1:8001/` reports the FAQ cache size.

## API reference

### Django (`http://127.0.0.1:8000`)

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Chat page |
| POST | `/api/chat/` | Body `{"session_id": "...", "message": "..."}` – get a reply and save it to history |
| GET | `/api/history/?session_id=...` | Chat history (all sessions if `session_id` is omitted) |
| GET | `/api/faqs/` | Active FAQ list used by the AI service |

### FastAPI (`http://127.0.0.1:8001`)

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Service status and cached FAQ count |
| POST | `/chat` | Body `{"message": "..."}` → `{response, confidence_score, source, matched_faq_id}` |
| POST | `/refresh-faqs` | Reload FAQs from Django and rebuild the embedding cache |

## Notes

- `ai_service/` uses flat imports (`from schemas import ...`), so start Uvicorn from inside the `ai_service` directory.
- Never commit your `.env` — keep `OPENAI_API_KEY` and `SECRET_KEY` private.
