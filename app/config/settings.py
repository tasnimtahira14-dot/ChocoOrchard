"""Load the Supabase settings the app needs.

Where the values come from, in order:
1. `.streamlit/secrets.toml` (local) or the Streamlit Cloud "Secrets" box, section [supabase]
2. Environment variables / `.env` (handy for scripts and tests)

Only the PUBLISHABLE key is ever loaded here. The secret key is for the teacher's
seed/reset scripts and must never reach the app (NFR-SEC-03).
"""

from __future__ import annotations

import os
from dataclasses import dataclass

import streamlit as st
from dotenv import load_dotenv

DEFAULT_STORAGE_BUCKET = "product-images"


class SettingsError(RuntimeError):
    """Raised when required settings are missing or unsafe.

    The message never contains the secret values themselves, because messages
    can end up on screen or in logs.
    """


@dataclass(frozen=True)
class SupabaseSettings:
    url: str
    publishable_key: str
    storage_bucket: str = DEFAULT_STORAGE_BUCKET


def _read_streamlit_secrets() -> dict[str, str]:
    """Return the [supabase] section of Streamlit secrets, or {} if there is none."""
    try:
        section = st.secrets.get("supabase", {})
        return dict(section)
    except Exception:  # noqa: BLE001 - st.secrets raises if no secrets file exists; that's fine here
        return {}


def load_supabase_settings() -> SupabaseSettings:
    """Read and check the Supabase settings. Fails fast with a clear message."""
    load_dotenv()  # does nothing if there is no .env file
    secrets = _read_streamlit_secrets()

    url = (secrets.get("url") or os.getenv("SUPABASE_URL") or "").strip()
    key = (secrets.get("publishable_key") or os.getenv("SUPABASE_PUBLISHABLE_KEY") or "").strip()
    bucket = (
        secrets.get("storage_bucket")
        or os.getenv("SUPABASE_STORAGE_BUCKET")
        or DEFAULT_STORAGE_BUCKET
    ).strip()

    missing = [name for name, value in (("url", url), ("publishable_key", key)) if not value]
    if missing:
        raise SettingsError(
            "Supabase settings are missing: "
            + ", ".join(missing)
            + ". Copy .streamlit/secrets.toml.example to .streamlit/secrets.toml and fill it in."
        )

    # Safety net: refuse to run the app with the secret key. It bypasses every
    # Row Level Security rule, so one leak would expose all data.
    if key.startswith("sb_secret_"):
        raise SettingsError(
            "The app was given a SECRET key. Use the publishable key (sb_publishable_...) instead."
        )

    if not url.startswith("https://") and not url.startswith("http://localhost"):
        raise SettingsError(
            "The Supabase url must start with https:// (or http://localhost for local Supabase)."
        )

    return SupabaseSettings(url=url, publishable_key=key, storage_bucket=bucket)
