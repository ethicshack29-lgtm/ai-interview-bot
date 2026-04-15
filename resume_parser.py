"""
resume_parser.py
----------------
Handles resume upload, text extraction (PDF/DOCX), skill detection using
spaCy + keyword matching, and role identification.
"""

import re
import pdfplumber
from docx import Document
import spacy

# Load spaCy model (small English model)
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    # If model not found, download it programmatically
    import subprocess, sys
    subprocess.check_call([sys.executable, "-m", "spacy", "download", "en_core_web_sm"])
    nlp = spacy.load("en_core_web_sm")


# ── Master skill list (lowercase) ──────────────────────────────────────────
KNOWN_SKILLS = {
    # Programming Languages
    "python", "java", "javascript", "typescript", "c", "c++", "c#", "go",
    "rust", "ruby", "php", "swift", "kotlin", "scala", "r", "matlab",
    "perl", "dart", "lua",

    # Web
    "html", "css", "react", "angular", "vue", "node.js", "express",
    "django", "flask", "fastapi", "next.js", "tailwind", "bootstrap",
    "graphql", "rest", "restful",

    # Data / ML / AI
    "machine learning", "deep learning", "nlp", "natural language processing",
    "computer vision", "tensorflow", "pytorch", "keras", "scikit-learn",
    "pandas", "numpy", "matplotlib", "seaborn", "opencv", "spacy",
    "transformers", "huggingface", "llm", "generative ai", "data science",
    "data analysis", "data engineering", "statistics", "big data",

    # Databases
    "sql", "mysql", "postgresql", "mongodb", "redis", "sqlite",
    "oracle", "cassandra", "elasticsearch", "dynamodb", "firebase",

    # Cloud / DevOps
    "aws", "azure", "gcp", "docker", "kubernetes", "terraform",
    "ci/cd", "jenkins", "github actions", "linux", "bash", "git",
    "nginx", "apache",

    # Other
    "agile", "scrum", "jira", "microservices", "api", "oop",
    "design patterns", "system design", "data structures", "algorithms",
    "testing", "unit testing", "selenium", "automation",
    "power bi", "tableau", "excel", "spark", "hadoop", "airflow",
    "android", "ios", "flutter", "react native",
}


# ── Role mapping ───────────────────────────────────────────────────────────
ROLE_RULES = [
    ({"machine learning", "deep learning", "tensorflow", "pytorch", "data science"},
     "Machine Learning Engineer / Data Scientist"),
    ({"data analysis", "pandas", "sql", "power bi", "tableau", "excel", "statistics"},
     "Data Analyst"),
    ({"react", "angular", "vue", "html", "css", "javascript", "typescript"},
     "Frontend Developer"),
    ({"node.js", "express", "django", "flask", "fastapi", "java", "spring"},
     "Backend Developer"),
    ({"docker", "kubernetes", "aws", "azure", "gcp", "terraform", "ci/cd"},
     "DevOps / Cloud Engineer"),
    ({"android", "kotlin", "ios", "swift", "flutter", "react native"},
     "Mobile App Developer"),
    ({"python"},
     "Python Developer"),
]


def extract_text_from_pdf(file) -> str:
    """Extract all text from an uploaded PDF file."""
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text


def extract_text_from_docx(file) -> str:
    """Extract all text from an uploaded DOCX file."""
    doc = Document(file)
    return "\n".join([para.text for para in doc.paragraphs if para.text.strip()])


def clean_text(text: str) -> str:
    """Basic text cleaning."""
    text = re.sub(r'\s+', ' ', text)          # collapse whitespace
    text = re.sub(r'[^\w\s.+#/\-]', '', text) # keep useful chars
    return text.strip()


def extract_skills(text: str) -> list:
    """
    Extract skills from resume text using:
    1. Direct keyword matching against KNOWN_SKILLS.
    2. spaCy NER entities (ORG, PRODUCT) as supplementary signals.
    """
    text_lower = text.lower()

    # 1️⃣  Keyword matching (handles multi-word skills)
    found_skills = set()
    for skill in KNOWN_SKILLS:
        # Use word-boundary search for single-word skills,
        # simple 'in' check for multi-word skills
        if " " in skill:
            if skill in text_lower:
                found_skills.add(skill)
        else:
            # Match whole word only to avoid false positives (e.g. "r" inside "react")
            pattern = rf'\b{re.escape(skill)}\b'
            if re.search(pattern, text_lower):
                found_skills.add(skill)

    # 2️⃣  spaCy NER as supplementary (look for ORG / PRODUCT entities)
    doc = nlp(text[:5000])  # limit to first 5000 chars for speed
    for ent in doc.ents:
        ent_lower = ent.text.lower().strip()
        if ent.label_ in ("ORG", "PRODUCT") and ent_lower in KNOWN_SKILLS:
            found_skills.add(ent_lower)

    return sorted(found_skills)


def identify_role(skills: list) -> str:
    """Identify probable job role from extracted skills."""
    skill_set = set(skills)
    for required_skills, role in ROLE_RULES:
        if skill_set & required_skills:  # any intersection
            return role
    return "Software Developer"


def resume_score(skills: list, text: str) -> dict:
    """
    Score the resume on a 0–100 scale based on:
    - Number of skills detected           (up to 40 pts)
    - Years / experience keywords present  (up to 30 pts)
    - Education / degree keywords present  (up to 20 pts)
    - Certifications / project keywords    (up to 10 pts)

    Returns dict: {total, breakdown, label}
    """
    text_lower = text.lower()

    # ── Skills score (2 pts each, max 40) ────────────────────────────────────
    skill_pts = min(40, len(skills) * 2)

    # ── Experience keywords ───────────────────────────────────────────────────
    exp_keywords = ["year", "years", "experience", "worked", "developed", "managed",
                    "led", "built", "designed", "implemented", "senior", "junior",
                    "intern", "internship", "professional", "industry"]
    exp_hits = sum(1 for kw in exp_keywords if kw in text_lower)
    exp_pts = min(30, exp_hits * 3)

    # ── Education keywords ────────────────────────────────────────────────────
    edu_keywords = ["bachelor", "master", "phd", "degree", "university", "college",
                    "b.tech", "m.tech", "b.sc", "m.sc", "engineering", "computer science",
                    "graduated", "diploma", "certification"]
    edu_hits = sum(1 for kw in edu_keywords if kw in text_lower)
    edu_pts = min(20, edu_hits * 4)

    # ── Certifications / Projects ─────────────────────────────────────────────
    cert_keywords = ["certified", "certification", "aws certified", "project", "github",
                     "portfolio", "published", "open source", "contribution", "hackathon"]
    cert_hits = sum(1 for kw in cert_keywords if kw in text_lower)
    cert_pts = min(10, cert_hits * 3)

    total = skill_pts + exp_pts + edu_pts + cert_pts

    if total >= 80:
        label = "Excellent"
    elif total >= 60:
        label = "Good"
    elif total >= 40:
        label = "Average"
    else:
        label = "Needs Improvement"

    return {
        "total": total,
        "breakdown": {
            "Skills": skill_pts,
            "Experience": exp_pts,
            "Education": edu_pts,
            "Certifications/Projects": cert_pts,
        },
        "label": label,
    }


def parse_resume(uploaded_file) -> dict:
    """
    Main entry point. Accepts a Streamlit UploadedFile object.
    Returns dict with raw_text, cleaned_text, skills, role, and resume_score.
    """
    filename = uploaded_file.name.lower()

    if filename.endswith(".pdf"):
        raw_text = extract_text_from_pdf(uploaded_file)
    elif filename.endswith(".docx"):
        raw_text = extract_text_from_docx(uploaded_file)
    else:
        return {"error": "Unsupported file format. Please upload PDF or DOCX."}

    cleaned = clean_text(raw_text)
    skills = extract_skills(cleaned)
    role = identify_role(skills)
    score = resume_score(skills, cleaned)

    return {
        "raw_text": raw_text,
        "cleaned_text": cleaned,
        "skills": skills,
        "role": role,
        "resume_score": score,
    }
