"""
utils/scoring.py
----------------
Centralised scoring utilities used across all phases.
"""


def weighted_overall(
    resume_score: int,   # /100
    aptitude_score: int, # /100
    tech_score: float,   # /10  → normalised to /100
    hr_score: float,     # /10  → normalised to /100
) -> int:
    """
    Compute the weighted overall score (0–100).

    Weights:
      Resume   10%
      Aptitude 20%
      Technical 45%
      HR        25%
    """
    tech_pct = round(tech_score * 10)
    hr_pct   = round(hr_score * 10)
    overall  = (
        resume_score   * 0.10 +
        aptitude_score * 0.20 +
        tech_pct       * 0.45 +
        hr_pct         * 0.25
    )
    return max(0, min(100, round(overall)))


def overall_label(score: int) -> str:
    """Human-readable label for an overall score."""
    if score >= 85:
        return "🌟 Outstanding"
    elif score >= 70:
        return "✅ Strong Candidate"
    elif score >= 55:
        return "📈 Promising"
    elif score >= 40:
        return "⚠️ Below Average"
    else:
        return "❌ Needs Significant Improvement"


def tech_avg(results: list) -> float:
    """Average technical score from list of result dicts."""
    if not results:
        return 0.0
    return sum(r.get("score", 0) for r in results) / len(results)


def hr_avg(results: list) -> float:
    """Average HR score from list of result dicts."""
    if not results:
        return 0.0
    return sum(r.get("score", 0) for r in results) / len(results)


def aptitude_pct(correct: int, total: int) -> int:
    """Convert raw MCQ score to percentage."""
    if total == 0:
        return 0
    return round((correct / total) * 100)


def score_label(score: int) -> str:
    """Label for a 0-100 score."""
    if score >= 80:
        return "Excellent"
    elif score >= 60:
        return "Good"
    elif score >= 40:
        return "Average"
    else:
        return "Poor"


def generate_strengths(
    resume_score: int,
    apt_pct: int,
    tech_avg_val: float,
    hr_avg_val: float,
    domain: str,
) -> list:
    """Auto-generate a list of candidate strengths."""
    out = []
    if resume_score >= 60:
        out.append("Well-structured resume demonstrating solid skills coverage.")
    if apt_pct >= 70:
        out.append("Strong quantitative and logical reasoning ability.")
    if tech_avg_val >= 7:
        out.append(f"Excellent technical understanding in {domain} domain.")
    elif tech_avg_val >= 5:
        out.append("Good grasp of core technical concepts.")
    if hr_avg_val >= 7:
        out.append("Professional and confident communication in behavioral round.")
    if not out:
        out.append("Completed all interview phases — demonstrating commitment and perseverance.")
    return out


def generate_improvements(
    resume_score: int,
    apt_pct: int,
    tech_avg_val: float,
    hr_avg_val: float,
) -> list:
    """Auto-generate a list of improvement areas."""
    out = []
    if resume_score < 55:
        out.append("Strengthen your resume with quantified achievements and more relevant projects.")
    if apt_pct < 60:
        out.append("Practice quantitative aptitude and logical reasoning problems daily.")
    if tech_avg_val < 6:
        out.append("Deep-dive into core technical concepts with projects and coding practice.")
    elif tech_avg_val < 8:
        out.append("Supplement technical answers with real-world examples and edge cases.")
    if hr_avg_val < 6:
        out.append("Structure behavioral answers using the STAR method (Situation, Task, Action, Result).")
    if not out:
        out.append("Aim to push scores above 85% in each phase for top-tier performance.")
    return out
