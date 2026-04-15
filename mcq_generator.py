"""
mcq_generator.py
----------------
Generates MCQ questions for two modes:
  1. generate_aptitude_mcqs(n)       — quantitative + logical reasoning
  2. generate_domain_mcqs(skills, n) — skill-based technical MCQs

Both modes use JSON question banks from data/questions/.
Falls back to in-memory bank if JSON not found.
"""

import os
import json
import random

# ── Path helpers ──────────────────────────────────────────────────────────────
_QUESTIONS_DIR = os.path.join(os.path.dirname(__file__), "data", "questions")


def _load_json(fname: str) -> list:
    path = os.path.join(_QUESTIONS_DIR, fname)
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


# ── Aptitude MCQs ─────────────────────────────────────────────────────────────

def generate_aptitude_mcqs(num_questions: int = 5) -> list:
    """
    Select `num_questions` aptitude MCQs (mix of quantitative + logical).
    Returns list of dicts: {question, options, answer, explanation, type}.
    """
    bank = _load_json("aptitude.json")

    if not bank:
        # Fallback minimal bank
        bank = _FALLBACK_APTITUDE

    quant = [q for q in bank if q.get("type") == "quantitative"]
    logic  = [q for q in bank if q.get("type") == "logical"]

    # Balance: ~60% quant, ~40% logical
    n_quant = max(1, round(num_questions * 0.6))
    n_logic = num_questions - n_quant

    selected  = random.sample(quant, min(n_quant, len(quant)))
    selected += random.sample(logic, min(n_logic, len(logic)))

    # If still short, pad with whatever is available
    if len(selected) < num_questions:
        remaining = [q for q in bank if q not in selected]
        selected += random.sample(remaining, min(num_questions - len(selected), len(remaining)))

    random.shuffle(selected)
    return selected[:num_questions]


# ── Domain / Skill-based MCQs ─────────────────────────────────────────────────

# In-memory MCQ bank (same as before, kept for backward compat + as fallback)
_SKILL_MCQ_BANK = {
    "python": [
        {
            "question": "What is the output of `type([])`  in Python?",
            "options": {"A": "<class 'list'>", "B": "<class 'array'>", "C": "<class 'tuple'>", "D": "<class 'dict'>"},
            "answer": "A",
            "explanation": "`[]` creates an empty list. `type([])` returns `<class 'list'>`.",
            "skill": "python",
        },
        {
            "question": "Which of the following is an immutable data type in Python?",
            "options": {"A": "List", "B": "Dictionary", "C": "Tuple", "D": "Set"},
            "answer": "C",
            "explanation": "Tuples are immutable — they cannot be changed after creation.",
            "skill": "python",
        },
        {
            "question": "What does the `*args` parameter allow in a function?",
            "options": {
                "A": "Pass keyword arguments",
                "B": "Pass a variable number of positional arguments",
                "C": "Unpack a dictionary",
                "D": "Define a default parameter"
            },
            "answer": "B",
            "explanation": "`*args` allows a function to accept any number of positional arguments as a tuple.",
            "skill": "python",
        },
        {
            "question": "Which method removes and returns the last element from a list?",
            "options": {"A": "remove()", "B": "delete()", "C": "pop()", "D": "discard()"},
            "answer": "C",
            "explanation": "`list.pop()` removes and returns the last element; `pop(i)` removes index i.",
            "skill": "python",
        },
        {
            "question": "What is a Python generator?",
            "options": {
                "A": "A function that returns a list",
                "B": "A class that creates objects automatically",
                "C": "A function that yields values one at a time using `yield`",
                "D": "A built-in for random number generation"
            },
            "answer": "C",
            "explanation": "Generators use `yield` to lazily produce values, saving memory for large sequences.",
            "skill": "python",
        },
    ],
    "machine learning": [
        {
            "question": "Which technique prevents overfitting in neural networks?",
            "options": {"A": "Gradient Descent", "B": "Dropout", "C": "Feature Scaling", "D": "PCA"},
            "answer": "B",
            "explanation": "Dropout randomly deactivates neurons during training, reducing co-dependency and overfitting.",
            "skill": "machine learning",
        },
        {
            "question": "What does 'supervised learning' mean?",
            "options": {
                "A": "Training without any data",
                "B": "Training with labelled input-output pairs",
                "C": "Clustering data without labels",
                "D": "Reinforcing actions by rewards"
            },
            "answer": "B",
            "explanation": "Supervised learning uses labelled data so the model learns input → output mapping.",
            "skill": "machine learning",
        },
        {
            "question": "Which algorithm is a tree-based ensemble method?",
            "options": {"A": "Linear Regression", "B": "KNN", "C": "Random Forest", "D": "SVM"},
            "answer": "C",
            "explanation": "Random Forest builds multiple decision trees and averages their predictions (bagging).",
            "skill": "machine learning",
        },
    ],
    "sql": [
        {
            "question": "Which SQL clause filters rows AFTER aggregation?",
            "options": {"A": "WHERE", "B": "GROUP BY", "C": "HAVING", "D": "ORDER BY"},
            "answer": "C",
            "explanation": "`HAVING` filters groups after `GROUP BY`; `WHERE` filters before aggregation.",
            "skill": "sql",
        },
        {
            "question": "Which JOIN returns all rows from both tables including unmatched rows?",
            "options": {"A": "INNER JOIN", "B": "LEFT JOIN", "C": "CROSS JOIN", "D": "FULL OUTER JOIN"},
            "answer": "D",
            "explanation": "FULL OUTER JOIN returns all rows from both tables; NULLs fill unmatched columns.",
            "skill": "sql",
        },
        {
            "question": "Which function returns the number of rows in a result set?",
            "options": {"A": "SUM()", "B": "AVG()", "C": "COUNT()", "D": "MAX()"},
            "answer": "C",
            "explanation": "`COUNT()` counts rows; `COUNT(column)` counts non-NULL values in that column.",
            "skill": "sql",
        },
    ],
    "javascript": [
        {
            "question": "What does `===` check in JavaScript compared to `==`?",
            "options": {
                "A": "Only value equality (with coercion)",
                "B": "Both value and type equality (strict)",
                "C": "Reference equality only",
                "D": "Arithmetic equality"
            },
            "answer": "B",
            "explanation": "`===` is strict equality — both value AND type must match.",
            "skill": "javascript",
        },
        {
            "question": "Which method creates a new array by applying a function to each element?",
            "options": {"A": "filter()", "B": "reduce()", "C": "forEach()", "D": "map()"},
            "answer": "D",
            "explanation": "`Array.map()` returns a new array with each element transformed by the callback.",
            "skill": "javascript",
        },
    ],
    "react": [
        {
            "question": "What hook is used to manage local component state in React?",
            "options": {"A": "useEffect", "B": "useContext", "C": "useState", "D": "useRef"},
            "answer": "C",
            "explanation": "`useState` hook lets functional components hold and update local state.",
            "skill": "react",
        },
    ],
    "docker": [
        {
            "question": "What is the purpose of a Dockerfile?",
            "options": {
                "A": "Store environment variables",
                "B": "Define instructions to build a Docker image",
                "C": "Run multiple containers simultaneously",
                "D": "Configure a network bridge"
            },
            "answer": "B",
            "explanation": "A Dockerfile contains step-by-step instructions to assemble an image.",
            "skill": "docker",
        },
    ],
    "aws": [
        {
            "question": "Which AWS service provides serverless function execution?",
            "options": {"A": "EC2", "B": "S3", "C": "Lambda", "D": "RDS"},
            "answer": "C",
            "explanation": "AWS Lambda runs code in response to events without provisioning servers.",
            "skill": "aws",
        },
    ],
    "data science": [
        {
            "question": "What does EDA stand for in data science?",
            "options": {
                "A": "Extended Data Analysis",
                "B": "Exploratory Data Analysis",
                "C": "Encoded Data Architecture",
                "D": "External Data Aggregation"
            },
            "answer": "B",
            "explanation": "EDA is the process of visually and statistically exploring data before modelling.",
            "skill": "data science",
        },
        {
            "question": "What is PCA used for?",
            "options": {
                "A": "Classification",
                "B": "Dimensionality reduction",
                "C": "Text tokenization",
                "D": "Outlier detection"
            },
            "answer": "B",
            "explanation": "Principal Component Analysis reduces feature dimensions while retaining maximum variance.",
            "skill": "data science",
        },
    ],
    "_general": [
        {
            "question": "Which HTTP method is used to retrieve data from a server?",
            "options": {"A": "POST", "B": "PUT", "C": "DELETE", "D": "GET"},
            "answer": "D",
            "explanation": "HTTP GET requests data from a server without modifying it.",
            "skill": "general",
        },
        {
            "question": "What is Big O notation used to describe?",
            "options": {
                "A": "Code style",
                "B": "Algorithm time/space complexity",
                "C": "Database schema",
                "D": "Network bandwidth"
            },
            "answer": "B",
            "explanation": "Big O notation describes the upper-bound growth rate of an algorithm's time or space requirements.",
            "skill": "general",
        },
        {
            "question": "Which data structure operates on LIFO principle?",
            "options": {"A": "Queue", "B": "Linked List", "C": "Stack", "D": "Heap"},
            "answer": "C",
            "explanation": "A Stack is Last-In-First-Out.",
            "skill": "general",
        },
        {
            "question": "What is version control?",
            "options": {
                "A": "Managing software licences",
                "B": "Tracking and managing changes to source code over time",
                "C": "Optimising database queries",
                "D": "Monitoring server uptime"
            },
            "answer": "B",
            "explanation": "VCS tools like Git record changes to files so you can review history and collaborate.",
            "skill": "general",
        },
    ],
}

_SKILL_ALIASES = {
    "deep learning": "machine learning",
    "nlp": "machine learning",
    "natural language processing": "machine learning",
    "tensorflow": "machine learning",
    "pytorch": "machine learning",
    "scikit-learn": "machine learning",
    "pandas": "data science",
    "numpy": "data science",
    "matplotlib": "data science",
    "seaborn": "data science",
    "data analysis": "data science",
    "statistics": "data science",
    "typescript": "javascript",
    "node.js": "javascript",
    "angular": "javascript",
    "vue": "javascript",
    "kubernetes": "docker",
    "terraform": "aws",
    "azure": "aws",
    "gcp": "aws",
}


def generate_domain_mcqs(skills: list, num_questions: int = 5) -> list:
    """
    Generate skill-specific MCQs from in-memory bank.
    Returns list of dicts with skill field injected.
    """
    pool = []
    resolved = set()

    for s in skills:
        key = _SKILL_ALIASES.get(s, s)
        if key in _SKILL_MCQ_BANK and key not in resolved:
            for q in _SKILL_MCQ_BANK[key]:
                pool.append(q)
            resolved.add(key)

    # Fill from all banks if not enough
    if len(pool) < num_questions:
        for key, items in _SKILL_MCQ_BANK.items():
            if key not in resolved and key != "_general":
                for q in items:
                    pool.append(q)

    # Fill with general fallback
    if len(pool) < num_questions:
        for q in _SKILL_MCQ_BANK["_general"]:
            pool.append(q)

    # Deduplicate by question text
    seen = set()
    unique = []
    for item in pool:
        if item["question"] not in seen:
            seen.add(item["question"])
            unique.append(item)

    random.shuffle(unique)
    return unique[:num_questions]


# ── Alias for backward compat ─────────────────────────────────────────────────
def generate_mcqs(skills: list, num_questions: int = 5) -> list:
    return generate_domain_mcqs(skills, num_questions)


# ── Fallback aptitude (in case JSON missing) ──────────────────────────────────
_FALLBACK_APTITUDE = [
    {
        "type": "quantitative",
        "question": "What is 15% of 200?",
        "options": {"A": "25", "B": "30", "C": "35", "D": "40"},
        "answer": "B",
        "explanation": "15% of 200 = (15/100) × 200 = 30"
    },
    {
        "type": "logical",
        "question": "Find the next: 2, 4, 8, 16, ?",
        "options": {"A": "24", "B": "30", "C": "32", "D": "36"},
        "answer": "C",
        "explanation": "Each term doubles: 16 × 2 = 32"
    },
    {
        "type": "quantitative",
        "question": "A and B together can complete a job in 10 days. A alone takes 15 days. B alone?",
        "options": {"A": "20 days", "B": "25 days", "C": "30 days", "D": "35 days"},
        "answer": "C",
        "explanation": "1/B = 1/10 - 1/15 = 1/30 → B = 30 days"
    },
    {
        "type": "logical",
        "question": "Odd one out: 4, 9, 16, 25, 35, 49",
        "options": {"A": "9", "B": "25", "C": "35", "D": "49"},
        "answer": "C",
        "explanation": "All others are perfect squares (2²,3²,4²,5²,7²). 35 is not."
    },
    {
        "type": "quantitative",
        "question": "Train 150m long passes a pole in 10 sec. Speed in km/h?",
        "options": {"A": "48 km/h", "B": "54 km/h", "C": "60 km/h", "D": "66 km/h"},
        "answer": "B",
        "explanation": "Speed = 150/10 = 15 m/s = 15 × 3.6 = 54 km/h"
    },
]
