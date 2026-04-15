"""
domain_detector.py
------------------
Detects the candidate's primary professional domain from resume text and skills.

Domains:
  data_science   — Python, ML, AI, Data Analysis, Statistics
  software       — Java, Web, DSA, System Design, DevOps
  finance        — Accounting, Excel, ROI, Finance, Banking
  business       — Marketing, Management, Operations, Sales
  general        — Fresher / mixed / no strong domain signal
"""

from typing import Tuple

# ── Domain keyword maps ───────────────────────────────────────────────────────
DOMAIN_SIGNALS = {
    "data_science": {
        "skills": {
            "python", "machine learning", "deep learning", "nlp",
            "natural language processing", "tensorflow", "pytorch", "keras",
            "scikit-learn", "pandas", "numpy", "matplotlib", "seaborn",
            "data science", "data analysis", "statistics", "big data",
            "spark", "hadoop", "airflow", "tableau", "power bi", "opencv",
            "transformers", "huggingface", "llm", "generative ai",
            "computer vision", "r", "matlab",
        },
        "text_keywords": [
            "machine learning", "neural network", "deep learning", "data science",
            "predictive model", "regression", "classification", "clustering",
            "feature engineering", "exploratory data analysis", "eda",
            "model training", "gradient descent", "random forest", "xgboost",
            "llm", "transformer", "nlp", "computer vision", "data pipeline",
            "a/b test", "statistical analysis",
        ],
        "weight": 2.0,
    },
    "software": {
        "skills": {
            "java", "javascript", "typescript", "c++", "c#", "go", "rust",
            "react", "angular", "vue", "node.js", "express", "django", "flask",
            "fastapi", "spring", "docker", "kubernetes", "aws", "azure", "gcp",
            "sql", "postgresql", "mongodb", "redis", "git", "linux", "bash",
            "microservices", "api", "rest", "graphql", "data structures",
            "algorithms", "system design", "ci/cd", "devops", "terraform",
            "html", "css", "android", "ios", "flutter", "react native",
        },
        "text_keywords": [
            "software developer", "software engineer", "backend", "frontend",
            "full stack", "web development", "api development", "database",
            "devops", "cloud", "system design", "object oriented", "agile",
            "microservice", "container", "deployment", "unit test",
        ],
        "weight": 1.8,
    },
    "finance": {
        "skills": {
            "excel", "sql", "accounting", "finance", "financial analysis",
            "bloomberg", "quickbooks", "sap", "tally", "vba",
        },
        "text_keywords": [
            "accounting", "financial reporting", "balance sheet", "income statement",
            "cash flow", "roi", "profit and loss", "tax", "audit", "compliance",
            "investment", "portfolio", "risk management", "financial model",
            "budgeting", "forecasting", "equity", "derivatives", "banking",
            "cfa", "cpa", "chartered accountant", "company secretary",
            "valuation", "merger", "acquisition", "treasury",
        ],
        "weight": 2.2,
    },
    "business": {
        "skills": {
            "marketing", "sales", "management", "crm", "salesforce",
            "google analytics", "seo", "content strategy",
        },
        "text_keywords": [
            "marketing", "sales", "business development", "strategy", "management",
            "operations", "supply chain", "product management", "project management",
            "customer success", "brand", "market research", "growth", "kpi",
            "leadership", "team management", "stakeholder", "consulting",
            "business analyst", "mba", "scrum", "agile project",
        ],
        "weight": 2.0,
    },
}

DOMAIN_LABELS = {
    "data_science": "Data Science / AI / ML",
    "software":     "Software / IT Engineering",
    "finance":      "Finance / Accounting",
    "business":     "Business / Management",
    "general":      "General / Fresher",
}


def detect_domain(skills: list, cleaned_text: str = "") -> Tuple[str, dict]:
    """
    Detect the primary professional domain.

    Parameters
    ----------
    skills       : list of str — lowercase skills from resume_parser
    cleaned_text : str — full cleaned resume text

    Returns
    -------
    (domain_key: str, scores: dict)
      domain_key — one of: data_science, software, finance, business, general
      scores     — raw scores per domain for transparency
    """
    skill_set = set(s.lower() for s in skills)
    text_lower = cleaned_text.lower()

    scores: dict[str, float] = {}

    for domain, config in DOMAIN_SIGNALS.items():
        # Skill intersection score
        skill_hits = len(skill_set & config["skills"])
        skill_score = skill_hits * config["weight"]

        # Text keyword score
        text_hits = sum(1 for kw in config["text_keywords"] if kw in text_lower)
        text_score = text_hits * 1.0

        scores[domain] = round(skill_score + text_score, 2)

    best = max(scores, key=scores.get)
    best_score = scores[best]

    # Threshold: only assign a domain if score is meaningful
    if best_score < 2.0:
        return "general", scores

    return best, scores


def domain_label(domain_key: str) -> str:
    """Return the human-readable label for a domain key."""
    return DOMAIN_LABELS.get(domain_key, "General / Fresher")


def experience_level(skills: list, text: str) -> str:
    """
    Estimate experience level from resume text.
    Returns: 'Fresher' | 'Junior (1-2 yrs)' | 'Mid-level (3-5 yrs)' | 'Senior (5+ yrs)'
    """
    text_lower = text.lower()

    senior_signals = ["senior", "lead", "principal", "staff", "architect", "head of",
                      "vp ", "director", "10 years", "8 years", "9 years"]
    mid_signals = ["3 years", "4 years", "5 years", "mid-level", "mid level"]
    junior_signals = ["1 year", "2 years", "junior", "associate", "entry level"]
    fresher_signals = ["fresher", "graduate", "final year", "intern", "no experience",
                       "recently graduated", "0 years"]

    for sig in senior_signals:
        if sig in text_lower:
            return "Senior (5+ yrs)"
    for sig in mid_signals:
        if sig in text_lower:
            return "Mid-level (3-5 yrs)"
    for sig in junior_signals:
        if sig in text_lower:
            return "Junior (1-2 yrs)"
    for sig in fresher_signals:
        if sig in text_lower:
            return "Fresher"

    # Fallback: estimate by skill count
    n = len(skills)
    if n >= 15:
        return "Mid-level (3-5 yrs)"
    elif n >= 8:
        return "Junior (1-2 yrs)"
    else:
        return "Fresher"
