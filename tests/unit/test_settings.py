"""Unit tests for loading Supabase settings (NFR-SEC-03: publishable key only)."""

from __future__ import annotations

import pytest

from app.config import settings

FAKE_URL = "https://example-project.supabase.co"


@pytest.fixture(autouse=True)
def no_real_secrets(monkeypatch):
    """Never read a developer's real .env or secrets.toml during tests."""
    monkeypatch.setattr(settings, "load_dotenv", lambda: None)
    monkeypatch.setattr(settings, "_read_streamlit_secrets", lambda: {})
    for name in ("SUPABASE_URL", "SUPABASE_PUBLISHABLE_KEY", "SUPABASE_STORAGE_BUCKET"):
        monkeypatch.delenv(name, raising=False)


def test_loads_publishable_key_from_environment(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", FAKE_URL)
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", "sb_publishable_test")

    loaded = settings.load_supabase_settings()

    assert loaded.url == FAKE_URL
    assert loaded.storage_bucket == "product-images"


def test_streamlit_secrets_win_over_environment(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "https://from-env.supabase.co")
    monkeypatch.setattr(
        settings,
        "_read_streamlit_secrets",
        lambda: {"url": FAKE_URL, "publishable_key": "sb_publishable_test"},
    )

    assert settings.load_supabase_settings().url == FAKE_URL


def test_missing_values_fail_fast_with_names_only():
    with pytest.raises(settings.SettingsError) as raised:
        settings.load_supabase_settings()

    assert "url" in str(raised.value)
    assert "publishable_key" in str(raised.value)


def test_secret_key_is_refused_and_not_printed(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", FAKE_URL)
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", "sb_secret_DO_NOT_LEAK")

    with pytest.raises(settings.SettingsError) as raised:
        settings.load_supabase_settings()

    assert "DO_NOT_LEAK" not in str(raised.value)


def test_plain_http_url_is_refused(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "http://example-project.supabase.co")
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", "sb_publishable_test")

    with pytest.raises(settings.SettingsError):
        settings.load_supabase_settings()
