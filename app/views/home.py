"""S1 — Home / Storefront (US-01).

Sections, top to bottom (doc 02 S1): hero, "What's inside" strip, Shop by category,
Staff picks, honest info band. The footer is drawn by the entry point on every page.

US-01 AC2: **Shop all flavors** opens the Shop page with no category filter.
"""

from __future__ import annotations

from html import escape

import streamlit as st

from app.components.cart_actions import add_to_cart
from app.components.product_card import badge_html, media_box_html, product_grid
from app.components.states import catalog_error
from app.components.theme import CATEGORY_COLORS, SUBTLE, TEXT
from app.models.catalog import CategorySummary, Product
from app.routes import pages
from app.services.catalog_service import (
    CatalogUnavailableError,
    image_url,
    list_categories,
    list_staff_picks,
)
from app.utils.formatting import plural

HERO_TITLE = "Real fruit flavor, wrapped in chocolate."
HERO_SUBTITLE = "Crunchy shell · soft mousse · fruit purée center."

# Doc 02 S1 §3: shell → mousse → fruit center.
INSIDE_STEPS = (
    (":material/egg:", "Crunchy chocolate shell", "Shaped and colored like the real fruit."),
    (":material/icecream:", "Soft chocolate mousse", "A light, creamy middle layer."),
    (":material/nutrition:", "Fruit purée center", "Made with purée of the matching fruit."),
)


def render() -> None:
    _hero()
    st.write("")
    _whats_inside()

    try:
        with st.spinner("Loading flavors…"):
            categories = list_categories()
            staff_picks = list_staff_picks()
    except CatalogUnavailableError as error:
        catalog_error(str(error))
        return

    _shop_by_category(categories)
    _staff_picks(staff_picks)
    _honest_info()


def _hero() -> None:
    text_col, image_col = st.columns([3, 2], gap="large", vertical_alignment="center")
    with text_col:
        st.markdown(
            f'<h1 class="co-hero-title">{HERO_TITLE}</h1>'
            f'<div class="co-hero-sub">{HERO_SUBTITLE}</div>',
            unsafe_allow_html=True,
        )
        st.write(
            "ChocoOrchard makes peach-sized chocolates that look like fruit — "
            "and taste like it, too. 13 flavors, from Mango to Dragon Fruit."
        )
        if st.button(
            "Shop all flavors", type="primary", icon=":material/storefront:", key="hero-shop"
        ):
            _go_to_shop(category=None)
    with image_col:
        # Hero picture placeholder until the real photo is uploaded (doc 02 §4.1 IMG-1).
        st.markdown(
            media_box_html(
                url=None,
                alt="",
                label="Mango · Strawberry · Peach · Cherry",
                background=SUBTLE,
                text_color=TEXT,
            ),
            unsafe_allow_html=True,
        )


def _whats_inside() -> None:
    st.subheader("What's inside")
    columns = st.columns(len(INSIDE_STEPS), gap="medium")
    for number, (column, (icon, title, text)) in enumerate(
        zip(columns, INSIDE_STEPS, strict=True), start=1
    ):
        with column, st.container(border=True):
            st.markdown(f"**Layer {number}** · {icon}")
            st.markdown(f"#### {title}")
            st.caption(text)


def _shop_by_category(categories: list[CategorySummary]) -> None:
    st.subheader("Shop by category")
    if not categories:
        st.info("Categories will appear here once the catalog is loaded.")
        return

    columns = st.columns(len(categories), gap="small")
    for column, category in zip(columns, categories, strict=True):
        with column:
            st.markdown(
                media_box_html(
                    url=image_url(category.image_path),
                    alt=category.image_alt or category.name,
                    label=category.name,
                    background=CATEGORY_COLORS.get(category.slug, SUBTLE),
                    text_color=TEXT,
                ),
                unsafe_allow_html=True,
            )
            st.markdown(
                f"**{escape(category.name)}**<br>"
                f"{badge_html(plural(category.product_count, 'flavor'))}",
                unsafe_allow_html=True,
            )
            if st.button(
                "Shop",
                key=f"category-{category.slug}",
                help=f"Shop {category.name}",
                width="stretch",
            ):
                _go_to_shop(category=category.slug)


def _staff_picks(products: list[Product]) -> None:
    st.subheader("Staff picks")
    if not products:
        st.info("Our staff picks will be back soon. Browse all flavors in the meantime.")
        return
    product_grid(products, on_add_to_cart=add_to_cart, key_prefix="home-picks")


def _honest_info() -> None:
    st.write("")
    st.markdown(
        '<div class="co-fresh-band"><strong>Contains milk and soy.</strong> '
        "Nutrition on every product page. A big treat — great for sharing.</div>",
        unsafe_allow_html=True,
    )


def _go_to_shop(*, category: str | None) -> None:
    """Open the Shop page, filtered to one category or showing everything."""
    query = {"category": category} if category else None
    st.switch_page(pages().shop, query_params=query)
