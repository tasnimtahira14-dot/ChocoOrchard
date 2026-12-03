"""Create the Supabase client used for PUBLIC data (the catalog).

Why a separate "public" client?
- Catalog data is the same for everyone, so one shared client is safe and fast.
- It never holds a user's sign-in session, so it can be shared between all
  visitors. Signed-in features (cart, orders) will use a per-user client that
  lives in st.session_state instead (NFR-AUTH-07, NFR-SEC-22).
"""

from __future__ import annotations

import streamlit as st
from supabase import Client, create_client

from app.config.settings import load_supabase_settings


@st.cache_resource(show_spinner=False)
def get_public_client() -> Client:
    """Return one shared Supabase client that uses only the publishable key."""
    settings = load_supabase_settings()
    return create_client(settings.url, settings.publishable_key)


def get_storage_bucket() -> str:
    """Name of the storage bucket that holds product and category images."""
    return load_supabase_settings().storage_bucket
