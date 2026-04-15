"""
database.py
-----------
Supabase integration for persistent interview data storage.

Tables required (run in Supabase SQL editor):
  CREATE TABLE users (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    email TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
  );

  CREATE TABLE interviews (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id TEXT NOT NULL,
    domain TEXT,
    resume_score INT,
    aptitude_score INT,
    technical_score INT,
    hr_score INT,
    overall_score INT,
    skills TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
  );

If SUPABASE_URL / SUPABASE_KEY are not set, all functions are no-ops and
return empty/None results — app runs in local-only mode.
"""

import os
import logging
from typing import Optional

logger = logging.getLogger(__name__)

# ── Load env vars ─────────────────────────────────────────────────────────────
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv optional

SUPABASE_URL = os.environ.get("SUPABASE_URL", "")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "")

_client = None


def get_client():
    """Lazy-load and return the Supabase client. Returns None if not configured."""
    global _client
    if _client is not None:
        return _client

    if not SUPABASE_URL or not SUPABASE_KEY:
        return None

    try:
        from supabase import create_client
        _client = create_client(SUPABASE_URL, SUPABASE_KEY)
        return _client
    except ImportError:
        logger.warning("supabase package not installed — running in local-only mode.")
        return None
    except Exception as e:
        logger.error(f"Supabase connection failed: {e}")
        return None


def is_connected() -> bool:
    """Return True if Supabase is configured and reachable."""
    return get_client() is not None


# ── Users ─────────────────────────────────────────────────────────────────────

def upsert_user(username: str, email: str = "") -> bool:
    """Insert or update a user record. Returns True on success."""
    client = get_client()
    if not client:
        return False
    try:
        client.table("users").upsert(
            {"username": username, "email": email},
            on_conflict="username"
        ).execute()
        return True
    except Exception as e:
        logger.error(f"upsert_user failed: {e}")
        return False


# ── Interviews ────────────────────────────────────────────────────────────────

def save_interview(
    username: str,
    domain: str,
    resume_score: int,
    aptitude_score: int,
    technical_score: int,
    hr_score: int,
    overall_score: int,
    skills: list,
) -> bool:
    """
    Insert a completed interview record.
    Returns True on success, False on failure or not configured.
    """
    client = get_client()
    if not client:
        return False
    try:
        client.table("interviews").insert({
            "user_id": username,
            "domain": domain,
            "resume_score": resume_score,
            "aptitude_score": aptitude_score,
            "technical_score": technical_score,
            "hr_score": hr_score,
            "overall_score": overall_score,
            "skills": ", ".join(skills[:20]),  # store as comma-separated string
        }).execute()
        return True
    except Exception as e:
        logger.error(f"save_interview failed: {e}")
        return False


def fetch_interview_history(username: str, limit: int = 10) -> list:
    """
    Fetch the last `limit` interview records for a user.
    Returns list of dicts, or [] on failure.
    """
    client = get_client()
    if not client:
        return []
    try:
        response = (
            client.table("interviews")
            .select("*")
            .eq("user_id", username)
            .order("created_at", desc=True)
            .limit(limit)
            .execute()
        )
        return response.data or []
    except Exception as e:
        logger.error(f"fetch_interview_history failed: {e}")
        return []


def fetch_all_users_stats() -> list:
    """Fetch aggregate stats for the admin dashboard."""
    client = get_client()
    if not client:
        return []
    try:
        response = (
            client.table("interviews")
            .select("user_id, domain, overall_score, created_at")
            .order("created_at", desc=True)
            .limit(50)
            .execute()
        )
        return response.data or []
    except Exception as e:
        logger.error(f"fetch_all_users_stats failed: {e}")
        return []
