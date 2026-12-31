"""Login (username + kata sandi, atau Google) dan hak akses berbasis peran."""
from __future__ import annotations

import streamlit as st

from .core import now
from .security import verify_password
from .store import BaseStore


def google_enabled() -> bool:
    try:
        return "auth" in st.secrets and "google" in st.secrets["auth"]
    except Exception:
        return False


def current_user() -> dict | None:
    return st.session_state.get("user")


def login_password(store: BaseStore, username: str, password: str) -> tuple[bool, str]:
    users = store.read("users")
    row = users[users["username"].str.lower() == username.strip().lower()]
    if row.empty or not verify_password(password, row.iloc[0]["pw_hash"]):
        return False, "Username atau kata sandi salah."
    u = row.iloc[0].to_dict()
    if not u["active"]:
        return False, "Akun ini dinonaktifkan. Hubungi admin."
    st.session_state["user"] = u
    return True, ""


def login_google(store: BaseStore) -> str:
    """Dipanggil saat st.user sudah login lewat Google. Hasil: 'ok', 'noaccess', atau 'none'."""
    if not google_enabled() or not getattr(st.user, "is_logged_in", False):
        return "none"
    email = str(st.user.get("email", "")).lower()
    users = store.read("users")
    row = users[users["email"].str.lower() == email]
    if not row.empty and bool(row.iloc[0]["active"]):
        st.session_state["user"] = row.iloc[0].to_dict()
        return "ok"
    st.session_state["guest"] = email
    pend = store.read("pending")
    if email and email not in set(pend["email"].str.lower()):
        store.append("pending", {"email": email, "requested_at": now().isoformat()})
    return "noaccess"


def logout():
    google = getattr(st.user, "is_logged_in", False)
    st.session_state.clear()
    if google:
        st.logout()
