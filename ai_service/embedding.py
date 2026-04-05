import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import logging

logger = logging.getLogger(__name__)
_model = None

def load_model():
    global _model
    if _model is None:
        try:
            from sentence_transformers import SentenceTransformer
            _model = SentenceTransformer("all-MiniLM-L6-v2")
            logger.info("SentenceTransformer model loaded successfully")
        except Exception as e:
            logger.error(f"Model load failed: {e}")
            _model = None
    return _model

def get_embedding(text: str):
    model = load_model()

    if model is None:
        return np.ones(384, dtype=float)

    try:
        emb = model.encode(text, normalize_embeddings=True)
        return np.array(emb, dtype=float)
    except Exception as e:
        logger.error(f"Embedding error: {e}")
        return np.ones(384, dtype=float)

def get_best_match(query: str, faq_items: list[dict], threshold: float = 0.70):
    if not faq_items:
        return None, 0.0

    try:
        query_embedding = np.array(get_embedding(query), dtype=float).reshape(1, -1)

        faq_embeddings = np.array(
            [np.array(faq.get("embedding", np.ones(384)), dtype=float) for faq in faq_items]
        )

        similarities = cosine_similarity(query_embedding, faq_embeddings)[0]

        best_index = int(np.argmax(similarities))
        best_score = float(similarities[best_index])

        if best_score >= threshold:
            return faq_items[best_index], round(best_score, 4)

        return None, round(best_score, 4)

    except Exception as e:
        logger.error(f"Matching error: {e}")
        return None, 0.0