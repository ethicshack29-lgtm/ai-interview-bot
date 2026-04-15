"""
evaluator.py
------------
Uses a pretrained Sentence-Transformer model (all-MiniLM-L6-v2) to evaluate
user answers against ideal answers via cosine similarity.
Provides a 0-10 score, qualitative feedback, and detailed metrics.
"""

import logging

logger = logging.getLogger(__name__)

# ── Model Loading ─────────────────────────────────────────────────────────────
_model = None


def _get_model():
    """Lazy-load the sentence-transformer model with safe error handling."""
    global _model
    if _model is None:
        try:
            from sentence_transformers import SentenceTransformer
            _model = SentenceTransformer("all-MiniLM-L6-v2")
        except Exception as e:
            logger.error(f"Could not load sentence-transformer model: {e}")
            _model = None
    return _model


def compute_similarity(user_answer: str, ideal_answer: str) -> float:
    """
    Compute cosine similarity between user answer and ideal answer
    using sentence embeddings. Returns float in [0.0, 1.0].
    Falls back to simple word-overlap Jaccard similarity if model unavailable.
    """
    model = _get_model()

    if model is not None:
        try:
            from sentence_transformers import util
            embeddings = model.encode([user_answer, ideal_answer], convert_to_tensor=True)
            similarity = util.cos_sim(embeddings[0], embeddings[1]).item()
            return max(0.0, min(1.0, similarity))
        except Exception as e:
            logger.warning(f"Embedding similarity failed, falling back to Jaccard: {e}")

    # ── Fallback: Jaccard word overlap ────────────────────────────────────────
    user_words = set(user_answer.lower().split())
    ideal_words = set(ideal_answer.lower().split())
    # Remove common stop words
    stopwords = {"the", "a", "an", "is", "it", "in", "of", "and", "to", "for",
                 "that", "this", "are", "be", "with", "as", "on", "was", "at"}
    user_words -= stopwords
    ideal_words -= stopwords
    if not user_words or not ideal_words:
        return 0.0
    intersection = user_words & ideal_words
    union = user_words | ideal_words
    return len(intersection) / len(union)


def score_answer(user_answer: str, ideal_answer: str) -> dict:
    """
    Evaluate a user's answer against the ideal answer.

    Returns dict with:
        similarity  : float  (0.0 – 1.0)
        score       : int    (0 – 10)
        label       : str    (Poor / Average / Good / Excellent)
        feedback    : str
    """
    if not user_answer.strip():
        return {
            "similarity": 0.0,
            "score": 0,
            "label": "Poor",
            "feedback": "You did not provide an answer. Please try to explain the concept in your own words."
        }

    similarity = compute_similarity(user_answer, ideal_answer)
    score = round(similarity * 10)

    if score <= 3:
        label = "Poor"
    elif score <= 6:
        label = "Average"
    elif score <= 8:
        label = "Good"
    else:
        label = "Excellent"

    feedback_map = {
        "Poor": (
            "Your answer needs significant improvement. Focus on understanding "
            "the core concept. Review the key terminology and try to explain "
            "with specific details rather than vague statements."
        ),
        "Average": (
            "You have the right idea but your answer lacks depth. Try to include "
            "specific details, examples, or technical terms to strengthen your explanation."
        ),
        "Good": (
            "Good answer! You demonstrated solid understanding. To reach excellence, "
            "try to include edge cases, comparisons, or real-world use cases."
        ),
        "Excellent": (
            "Excellent! Your answer is thorough and well-articulated. You clearly "
            "have a strong grasp of this topic."
        ),
    }

    return {
        "similarity": round(similarity, 3),
        "score": score,
        "label": label,
        "feedback": feedback_map[label],
    }


def score_with_detail(user_answer: str, ideal_answer: str) -> dict:
    """
    Extended scoring that adds word count and keyword density metrics.

    Returns all fields from score_answer() plus:
        word_count      : int
        keyword_density : float (0–1) — fraction of ideal keywords found in answer
    """
    base = score_answer(user_answer, ideal_answer)

    word_count = len(user_answer.split())

    # Keyword density: how many unique words from ideal are in user's answer
    ideal_words = set(ideal_answer.lower().split()) - {"the", "a", "is", "in", "of", "and", "to"}
    user_words = set(user_answer.lower().split())
    if ideal_words:
        keyword_density = round(len(ideal_words & user_words) / len(ideal_words), 3)
    else:
        keyword_density = 0.0

    return {**base, "word_count": word_count, "keyword_density": keyword_density}
