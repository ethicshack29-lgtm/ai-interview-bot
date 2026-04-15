"""
auth.py
-------
Authentication wrapper using streamlit-authenticator.
Handles login, logout, and session state for authenticated users.
Uses config.yaml for credential storage.
Gracefully handles missing or malformed config.
"""

import os
import yaml
import streamlit as st
from yaml.loader import SafeLoader
import database

# ── Config path ───────────────────────────────────────────────────────────────
CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.yaml")


def _ensure_config():
    """Create a default config.yaml if it does not exist."""
    if not os.path.exists(CONFIG_PATH):
        import bcrypt
        # Hash the default demo passwords
        def _hash(pw: str) -> str:
            return bcrypt.hashpw(pw.encode(), bcrypt.gensalt()).decode()

        default_config = {
            "credentials": {
                "usernames": {
                    "admin": {
                        "name": "Admin User",
                        "email": "admin@interviewbot.ai",
                        "password": _hash("admin123"),
                        "roles": ["admin"],
                    },
                    "demo": {
                        "name": "Demo Candidate",
                        "email": "demo@interviewbot.ai",
                        "password": _hash("demo123"),
                        "roles": ["user"],
                    },
                }
            },
            "cookie": {
                "name": "ai_interview_bot_auth",
                "key": "ai_interview_bot_secret_key_2024",
                "expiry_days": 7,
            },
        }
        with open(CONFIG_PATH, "w") as f:
            yaml.dump(default_config, f, default_flow_style=False)


def load_authenticator():
    """
    Load and return the stauth.Authenticate instance.
    Returns (authenticator, config) or (None, None) on failure.
    """
    _ensure_config()
    try:
        import streamlit_authenticator as stauth

        with open(CONFIG_PATH) as f:
            config = yaml.load(f, Loader=SafeLoader)

        authenticator = stauth.Authenticate(
            config["credentials"],
            config["cookie"]["name"],
            config["cookie"]["key"],
            config["cookie"]["expiry_days"],
        )
        return authenticator, config
    except ImportError:
        return None, None
    except Exception as e:
        st.error(f"Auth config error: {e}")
        return None, None


def save_config(config: dict):
    """Persist updated config back to config.yaml."""
    with open(CONFIG_PATH, "w") as f:
        yaml.dump(config, f, default_flow_style=False)


def render_login() -> bool:
    """
    Render the login form.
    Returns True if authenticated, False otherwise.
    Falls back to bypass mode if streamlit-authenticator is not installed.
    """
    authenticator, config = load_authenticator()

    if authenticator is None:
        # Fallback: bypass auth (streamlit-authenticator not installed)
        st.warning("⚠️ streamlit-authenticator not installed — running in guest mode.")
        if "authentication_status" not in st.session_state:
            st.session_state["authentication_status"] = True
            st.session_state["name"] = "Guest User"
            st.session_state["username"] = "guest"
        return True

    try:
        authenticator.login()
    except Exception as e:
        st.error(f"Login error: {e}")
        return False

    status = st.session_state.get("authentication_status")

    if status is True:
        st.session_state["_authenticator"] = authenticator
        database.upsert_user(st.session_state["username"], "")
        return True
    elif status is False:
        st.error("❌ Username or password is incorrect.")
        return False
    else:
        st.info("👆 Please enter your credentials to begin.")
        return False


def render_logout():
    """Render the logout button in the sidebar."""
    authenticator = st.session_state.get("_authenticator")
    if authenticator:
        try:
            authenticator.logout("🚪 Logout", "sidebar")
        except Exception:
            if st.sidebar.button("🚪 Logout"):
                for key in ["authentication_status", "name", "username", "_authenticator"]:
                    st.session_state.pop(key, None)
                st.rerun()
    else:
        if st.sidebar.button("🚪 Logout"):
            for key in ["authentication_status", "name", "username"]:
                st.session_state.pop(key, None)
            st.rerun()


def current_user() -> str:
    """Return the current authenticated username."""
    return st.session_state.get("username", "guest")


def current_name() -> str:
    """Return the current authenticated display name."""
    return st.session_state.get("name", "Guest")


def is_authenticated() -> bool:
    return st.session_state.get("authentication_status") is True
