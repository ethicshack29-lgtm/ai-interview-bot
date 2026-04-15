"""
hr_questions.py
---------------
HR / Behavioral interview round.
Provides:
  - HR_QUESTIONS : list of standard HR questions
  - evaluate_hr_answer(question_key, answer) : scores the answer using
    keyword matching + TextBlob sentiment analysis.
"""

import re

# ── HR Question Bank ──────────────────────────────────────────────────────────
HR_QUESTIONS = [
    {
        "key": "intro",
        "question": "Tell me about yourself and your professional background.",
        "hint": "Focus on your education, experience, and why you're here.",
        "keywords": ["experience", "background", "education", "project", "skill", "work", "graduate",
                     "degree", "internship", "career", "professional", "developed", "built", "studied"],
        "followup": "That's great! Can you walk me through one project you're most proud of?"
    },
    {
        "key": "strengths",
        "question": "What are your greatest strengths?",
        "hint": "Give 2-3 strengths with real examples.",
        "keywords": ["strength", "good at", "excel", "skill", "problem solving", "communication",
                     "teamwork", "leadership", "analytical", "creative", "fast learner", "detail",
                     "organized", "adaptable", "motivated", "dedicated", "technical"],
        "followup": "Can you give me a specific example of when that strength helped you succeed?"
    },
    {
        "key": "weaknesses",
        "question": "What is your greatest weakness, and how are you working to improve it?",
        "hint": "Be honest but show self-awareness and improvement steps.",
        "keywords": ["weakness", "improve", "working on", "challenge", "learning", "overcome",
                     "feedback", "mistake", "area", "growth", "better", "practice", "time management",
                     "public speaking", "perfectionist", "delegating"],
        "followup": "What specific steps have you taken in the last 6 months to address this?"
    },
    {
        "key": "why_hire",
        "question": "Why should we hire you over other candidates?",
        "hint": "Connect your unique skills to the role and company needs.",
        "keywords": ["unique", "value", "contribute", "skills", "experience", "passionate",
                     "dedicated", "results", "achieve", "team", "fit", "drive", "commitment",
                     "proven", "problem", "solution", "impact", "difference", "best"],
        "followup": "What specific value would you bring in the first 90 days?"
    },
    {
        "key": "goals",
        "question": "Where do you see yourself in 5 years?",
        "hint": "Show ambition aligned with the company's growth.",
        "keywords": ["grow", "lead", "advance", "career", "goal", "senior", "manager", "learn",
                     "expertise", "master", "contribute", "progress", "develop", "team", "impact",
                     "long-term", "vision", "plan", "aspire"],
        "followup": "How does this role specifically help you get there?"
    },
]

# Keyword weights per quality tier
_CONFIDENCE_WORDS = {"confident", "believe", "certain", "definitely", "absolutely", "committed", "passionate"}
_STRUCTURE_WORDS  = {"first", "second", "also", "additionally", "furthermore", "for example", "such as", "specifically"}
_VAGUE_WORDS      = {"good", "nice", "things", "stuff", "a lot", "really", "very", "kind of", "sort of"}


def _sentiment_score(text: str) -> float:
    """
    Return a sentiment polarity score in [-1, 1] using TextBlob.
    Falls back to a simple keyword heuristic if TextBlob is unavailable.
    """
    try:
        from textblob import TextBlob
        return TextBlob(text).sentiment.polarity
    except Exception:
        # Simple fallback: count positive vs negative words
        positive = {"great", "excellent", "good", "enjoy", "passionate", "love", "strong", "best", "achieve"}
        negative = {"bad", "hate", "fail", "weak", "difficult", "struggle", "problem", "never"}
        words = set(text.lower().split())
        pos = len(words & positive)
        neg = len(words & negative)
        if pos + neg == 0:
            return 0.0
        return (pos - neg) / (pos + neg)


def evaluate_hr_answer(question_key: str, answer: str) -> dict:
    """
    Evaluate an HR answer and return a score + feedback.

    Parameters
    ----------
    question_key : str  – matches HR_QUESTIONS[i]['key']
    answer       : str  – candidate's raw text answer

    Returns
    -------
    dict with:
        score           : int (0-10)
        label           : str (Poor / Average / Good / Excellent)
        sentiment       : str (Positive / Neutral / Negative)
        communication   : str (Basic / Clear / Professional)
        strengths_found : list[str]
        feedback        : str
    """
    if not answer or not answer.strip():
        return {
            "score": 0, "label": "Poor",
            "sentiment": "Neutral", "communication": "Basic",
            "strengths_found": [],
            "feedback": "No answer provided. Please articulate your thoughts clearly."
        }

    answer_lower = answer.lower()
    words = answer_lower.split()
    word_count = len(words)

    # Find the question config
    q_config = next((q for q in HR_QUESTIONS if q["key"] == question_key), None)
    keywords = q_config["keywords"] if q_config else []

    # ── Keyword hit rate ──────────────────────────────────────────────────────
    hits = [kw for kw in keywords if kw in answer_lower]
    keyword_score = min(10, round((len(hits) / max(len(keywords), 1)) * 10 * 1.5))

    # ── Length bonus (longer structured answers score higher) ─────────────────
    if word_count < 20:
        length_score = 2
    elif word_count < 50:
        length_score = 5
    elif word_count < 100:
        length_score = 7
    else:
        length_score = 9

    # ── Confidence words bonus ────────────────────────────────────────────────
    conf_count = sum(1 for w in _CONFIDENCE_WORDS if w in answer_lower)
    confidence_bonus = min(2, conf_count)

    # ── Structure words bonus ─────────────────────────────────────────────────
    struct_count = sum(1 for w in _STRUCTURE_WORDS if w in answer_lower)
    structure_bonus = min(2, struct_count)

    # ── Vague word penalty ────────────────────────────────────────────────────
    vague_count = sum(1 for w in _VAGUE_WORDS if w in answer_lower)
    vague_penalty = min(3, vague_count // 2)

    # ── Sentiment ─────────────────────────────────────────────────────────────
    polarity = _sentiment_score(answer)
    if polarity > 0.1:
        sentiment = "Positive"
        sentiment_bonus = 1
    elif polarity < -0.1:
        sentiment = "Negative"
        sentiment_bonus = -1
    else:
        sentiment = "Neutral"
        sentiment_bonus = 0

    # ── Final score ───────────────────────────────────────────────────────────
    raw = (keyword_score * 0.5 + length_score * 0.3 +
           confidence_bonus + structure_bonus + sentiment_bonus - vague_penalty)
    score = max(0, min(10, round(raw)))

    # ── Labels ────────────────────────────────────────────────────────────────
    if score <= 3:
        label = "Poor"
    elif score <= 5:
        label = "Average"
    elif score <= 7:
        label = "Good"
    else:
        label = "Excellent"

    # ── Communication level ───────────────────────────────────────────────────
    if word_count < 30 or struct_count == 0:
        communication = "Basic"
    elif struct_count >= 1 and word_count >= 50:
        communication = "Professional"
    else:
        communication = "Clear"

    # ── Feedback text ─────────────────────────────────────────────────────────
    feedback_parts = []
    if label == "Poor":
        feedback_parts.append("Your answer was too brief or lacked relevant content.")
        feedback_parts.append("Try to expand with specific examples and accomplishments.")
    elif label == "Average":
        feedback_parts.append("You covered the basics but the answer lacked depth.")
        if struct_count == 0:
            feedback_parts.append("Use a structured format (e.g., 'First… Additionally… For example…').")
    elif label == "Good":
        feedback_parts.append("Good answer with relevant points.")
        if vague_count > 2:
            feedback_parts.append("Replace vague words with specific, measurable examples.")
    else:
        feedback_parts.append("Excellent answer! Well-structured, confident, and specific.")

    if sentiment == "Negative":
        feedback_parts.append("Your tone came across as slightly negative — try to reframe challenges positively.")

    if word_count < 20:
        feedback_parts.append("Very short response — aim for at least 3-5 sentences.")

    return {
        "score": score,
        "label": label,
        "sentiment": sentiment,
        "communication": communication,
        "strengths_found": hits[:5],
        "feedback": " ".join(feedback_parts),
    }
