"""Shared page pieces: the footer and the error state."""

from __future__ import annotations

import streamlit as st

from app.services.catalog_service import clear_catalog_cache

DEMO_NOTICE = "Demo store — no real payments or emails."


def footer() -> None:
    """Footer on every page (US-01 AC1, doc 02 §5.2)."""
    st.divider()
    st.caption(
        "ChocoOrchard · Fruit-shaped chocolates with a crunchy shell, soft mousse "
        "and a fruit purée center · Contains milk and soy"
    )
    st.caption(f":material/info: {DEMO_NOTICE} Classroom demo project.")


def catalog_error(message: str) -> None:
    """Friendly error with a retry button; no technical details (doc 02 S16, NFR-SEC-20)."""
    st.error(f"{message} Please try again.", icon=":material/cloud_off:")
    if st.button("Try again", icon=":material/refresh:"):
        clear_catalog_cache()
        st.rerun()
