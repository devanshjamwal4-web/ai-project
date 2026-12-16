"""
Authentication & Authorization Module for AI Based Examination Seating Arrangement System.
Provides Teacher Incharge verification and role-based access management.
"""

import os


def verify_admin_credentials(username: str, password: str) -> bool:
    """
    Verify University Teacher Incharge credentials.
    Requires only two credentials: Username and Password.
    """
    u = username.strip().lower()
    p = password.strip()

    valid_accounts = {
        "incharge": ["dav@2026", "admin123", "incharge123"],
        "admin": ["dav@2026", "admin123"],
        "teacher": ["dav@2026", "teacher123"],
        "sanjeev.dhiman": ["dav@2026", "dhiman123"]
    }

    env_user = os.environ.get("SEATING_ADMIN_USER", "").strip().lower()
    env_pass = os.environ.get("SEATING_ADMIN_PASS", "").strip()
    if env_user and env_pass:
        valid_accounts[env_user] = [env_pass]

    return u in valid_accounts and p in valid_accounts[u]
