"""
Authentication & Authorization Module for AI Based Examination Seating Arrangement System.
Provides Teacher Incharge verification and role-based access management.

Credentials are never stored in source code. They are loaded from:
  1. Streamlit secrets (`.streamlit/secrets.toml` locally, or the Secrets panel
     on Streamlit Community Cloud), using either an `[admins]` table of
     `username = "password"` pairs or `SEATING_ADMIN_USER` / `SEATING_ADMIN_PASS`.
  2. Environment variables `SEATING_ADMIN_USER` / `SEATING_ADMIN_PASS`.

If no credentials are configured, every login attempt is rejected.
"""

import hmac
import os


def _read_streamlit_secrets() -> dict:
    try:
        import streamlit as st

        return {key: st.secrets[key] for key in st.secrets}
    except Exception:
        return {}


def load_admin_accounts() -> dict[str, str]:
    accounts: dict[str, str] = {}
    secrets = _read_streamlit_secrets()

    admins_table = secrets.get("admins")
    if admins_table:
        for user, pwd in dict(admins_table).items():
            user, pwd = str(user).strip().lower(), str(pwd).strip()
            if user and pwd:
                accounts[user] = pwd

    single_user = str(secrets.get("SEATING_ADMIN_USER") or os.environ.get("SEATING_ADMIN_USER", "")).strip().lower()
    single_pass = str(secrets.get("SEATING_ADMIN_PASS") or os.environ.get("SEATING_ADMIN_PASS", "")).strip()
    if single_user and single_pass:
        accounts[single_user] = single_pass

    return accounts


def admin_login_configured() -> bool:
    return bool(load_admin_accounts())


def verify_admin_credentials(username: str, password: str) -> bool:
    """Verify University Teacher Incharge credentials (Username and Password)."""
    u = (username or "").strip().lower()
    p = (password or "").strip()
    if not u or not p:
        return False

    expected = load_admin_accounts().get(u)
    if expected is None:
        return False
    return hmac.compare_digest(p.encode("utf-8"), expected.encode("utf-8"))
