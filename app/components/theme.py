"""Storefront colors and the small amount of custom CSS the theme needs.

`.streamlit/config.toml` already sets the page background, primary color and text
color. Streamlit's theme has no setting for heading color or colored badges, so
those come from the CSS below (doc 02 §3.2 and §10.2: "small custom CSS").

Keep the CSS small and tied to our own `co-` class names where possible: rules
that target Streamlit's generated classes can break when Streamlit is upgraded.
"""

from __future__ import annotations

import streamlit as st

# --- Color tokens (doc 02 §3.2) -------------------------------------------------
CREAM = "#FBF7F0"  # page background
SURFACE = "#FFFFFF"  # cards
SUBTLE = "#F3EADD"  # section bands
CHOCOLATE = "#3A2618"  # headings
TEXT = "#2B1D14"  # body text
TEXT_MUTED = "#6E5E50"  # captions
LEAF_GREEN = "#2E6F40"  # badges: Staff pick, counts, "real fruit" notes
LEAF_TINT = "#E6F2E8"  # background for fresh/info panels
BORDER = "#E5D9C8"  # card borders (decorative)
WARNING = "#9A5B00"  # low stock (real data only)
ERROR = "#A12B2B"  # out of stock

# Flavor colors for tags and image placeholders, keyed by lower-case flavor.
# Dark text on all of them, except Cherry, which is dark enough to need white text.
FLAVOR_COLORS: dict[str, str] = {
    "mango": "#FFB347",
    "strawberry": "#F4A3A3",
    "peach": "#FFCBA4",
    "orange": "#FFAD5C",
    "coconut": "#EFE7DA",
    "raspberry": "#EE8AAE",
    "banana": "#FFE58A",
    "watermelon": "#FF9AA2",
    "cherry": "#B3262E",
    "blueberry": "#9DB4E8",
    "grape": "#C3A6E0",
    "grapes": "#C3A6E0",
    "dragon fruit": "#F48CC8",
    "green apple": "#B5DD82",
}
WHITE_TEXT_FLAVORS = {"cherry"}

# One color per category for the category tiles when no image is uploaded yet.
CATEGORY_COLORS: dict[str, str] = {
    "berries": "#F4A3A3",
    "tropical": "#FFB347",
    "orchard": "#FFCBA4",
    "citrus": "#FFAD5C",
    "melons": "#FF9AA2",
    "vine": "#C3A6E0",
    "exotic": "#F48CC8",
}


def flavor_colors(flavor: str) -> tuple[str, str]:
    """Return (background, text) colors for a flavor tag. Unknown flavors get beige."""
    key = flavor.strip().lower()  # the seed uses "Dragon fruit"; the docs say "Dragon Fruit"
    background = FLAVOR_COLORS.get(key, SUBTLE)
    text = "#FFFFFF" if key in WHITE_TEXT_FLAVORS else TEXT
    return background, text


_CSS = f"""
<style>
  /* Headings: rich chocolate, serif when the browser has one (doc 02 §3.3). */
  .stApp h1, .stApp h2, .stApp h3, .stApp h4 {{
    color: {CHOCOLATE};
    font-family: "Fraunces", "Playfair Display", Georgia, "Times New Roman", serif;
    font-weight: 600;
  }}

  /* Pill badges: leaf green with white text (contrast about 6.4:1). */
  .co-badge {{
    display: inline-block;
    background: {LEAF_GREEN};
    color: #FFFFFF;
    border-radius: 999px;
    padding: 2px 10px;
    font-size: 0.8rem;
    font-weight: 600;
    line-height: 1.5;
    margin-right: 4px;
    white-space: nowrap;
  }}
  /* Flavor tags: same pill shape, colors set inline per flavor. */
  .co-tag {{
    display: inline-block;
    border-radius: 999px;
    padding: 2px 10px;
    font-size: 0.8rem;
    font-weight: 600;
    line-height: 1.5;
    margin-right: 4px;
    white-space: nowrap;
  }}

  /* Image box. The colored background and label show when the image file is
     missing; when it loads, the image covers them. */
  .co-media {{
    position: relative;
    aspect-ratio: 1 / 1;
    border-radius: 12px;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 8px;
  }}
  .co-media-label {{
    font-weight: 600;
    font-size: 1.05rem;
    text-align: center;
    padding: 8px;
  }}
  .co-media-img {{
    position: absolute;
    inset: 0;
    background-size: cover;
    background-position: center;
  }}

  .co-card-title {{
    color: {CHOCOLATE};
    font-size: 1.1rem;
    font-weight: 600;
    margin: 6px 0 2px 0;
  }}
  .co-price {{
    font-size: 1.15rem;
    font-weight: 700;
    font-variant-numeric: tabular-nums;
    color: {TEXT};
  }}
  .co-small {{ font-size: 0.875rem; color: {TEXT_MUTED}; }}
  .co-stock-low {{ font-size: 0.875rem; font-weight: 600; color: {WARNING}; }}
  .co-stock-out {{ font-size: 0.875rem; font-weight: 600; color: {ERROR}; }}

  .co-hero-title {{
    color: {CHOCOLATE};
    font-family: "Fraunces", "Playfair Display", Georgia, serif;
    font-size: 2.5rem;
    line-height: 1.2;
    font-weight: 600;
    margin: 0 0 12px 0;
  }}
  .co-hero-sub {{ font-size: 1.15rem; color: {TEXT_MUTED}; margin-bottom: 16px; }}

  .co-step {{
    background: {SURFACE};
    border: 1px solid {BORDER};
    border-radius: 12px;
    padding: 16px;
    height: 100%;
  }}
  .co-step-number {{ color: {LEAF_GREEN}; font-weight: 700; font-size: 0.85rem; }}
  .co-step-title {{ color: {CHOCOLATE}; font-weight: 600; font-size: 1.05rem; }}

  .co-fresh-band {{
    background: {LEAF_TINT};
    border-left: 4px solid {LEAF_GREEN};
    border-radius: 8px;
    padding: 12px 16px;
    color: {TEXT};
  }}
</style>
"""


def apply_theme() -> None:
    """Add the storefront CSS to the page. Call once per run, before drawing pages."""
    st.html(_CSS)
