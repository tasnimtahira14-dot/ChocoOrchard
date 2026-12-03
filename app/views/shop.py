"""S2 — Shop: all products or one category (US-02, plus US-03 grid and US-04 sort).

The selected category lives in the URL (`?category=berries`) so a category page
can be bookmarked or opened from a Home tile.

US-02 AC1: choosing Berries shows only Strawberry, Raspberry and Blueberry.
US-02 AC2: the title shows the category name and product count ("Berries · 3 flavors").
"""

from __future__ import annotations

import streamlit as st

from app.components.cart_actions import add_to_cart
from app.components.product_card import product_grid
from app.components.states import catalog_error
from app.models.catalog import CategorySummary
from app.services.catalog_service import CatalogUnavailableError, list_categories, list_products
from app.utils.formatting import plural
from app.utils.product_sorting import DEFAULT_SORT, SORT_OPTIONS, only_in_stock, sort_products

ALL = "all"  # pill value for "no category filter"
CATEGORY_KEY = "shop_category"  # widget key for the category pills
SYNCED_URL_KEY = "_shop_category_from_url"  # last URL value copied into the pills


def render() -> None:
    try:
        with st.spinner("Loading flavors…"):
            categories = list_categories()
    except CatalogUnavailableError as error:
        catalog_error(str(error))
        return

    by_slug = {category.slug: category for category in categories}
    selected_slug = _selected_category_slug(by_slug)
    selected = by_slug.get(selected_slug) if selected_slug != ALL else None

    try:
        with st.spinner("Loading flavors…"):
            products = list_products(selected.slug if selected else None)
    except CatalogUnavailableError as error:
        catalog_error(str(error))
        return

    # US-02 AC2: name + count of the category (or of everything).
    title = selected.name if selected else "All flavors"
    st.title(f"{title} · {plural(len(products), 'flavor')}")

    _category_pills(categories)
    sort_key, in_stock_only = _sort_and_stock_controls()

    shown = sort_products(products, sort_key)
    if in_stock_only:
        shown = only_in_stock(shown)
        if len(shown) != len(products):
            st.caption(f"Showing {len(shown)} of {len(products)} — out-of-stock flavors hidden.")

    if not shown:
        st.info("No flavors match. Try another category or clear the filters.")
        # A callback, because widget values can't be changed after the widgets are drawn.
        st.button("Clear filters", icon=":material/filter_alt_off:", on_click=_clear_filters)
        return

    product_grid(shown, on_add_to_cart=add_to_cart, key_prefix="shop")


# ---------------------------------------------------------------------------
# Category selection: URL <-> pills
# ---------------------------------------------------------------------------
def _selected_category_slug(by_slug: dict[str, CategorySummary]) -> str:
    """Read ?category= from the URL and keep the pills in step with it.

    The URL wins when it changes (a Home tile or a bookmark); otherwise the pills
    keep whatever the shopper last clicked.
    """
    from_url = str(st.query_params.get("category", ALL)).strip().lower() or ALL
    if from_url != ALL and from_url not in by_slug:
        st.warning("We couldn't find that category, so here are all our flavors.")
        st.query_params.pop("category", None)
        from_url = ALL

    if st.session_state.get(SYNCED_URL_KEY) != from_url:
        st.session_state[CATEGORY_KEY] = from_url
        st.session_state[SYNCED_URL_KEY] = from_url
    return st.session_state.get(CATEGORY_KEY) or ALL


def _category_pills(categories: list[CategorySummary]) -> None:
    labels = {ALL: "All flavors", **{c.slug: c.name for c in categories}}
    st.pills(
        "Category",
        options=list(labels),
        format_func=labels.__getitem__,
        selection_mode="single",
        key=CATEGORY_KEY,
        on_change=_on_category_change,
        label_visibility="collapsed",
    )


def _on_category_change() -> None:
    # Clicking the selected pill again un-selects it; treat that as "All flavors".
    slug = st.session_state.get(CATEGORY_KEY) or ALL
    st.session_state[CATEGORY_KEY] = slug
    st.session_state[SYNCED_URL_KEY] = slug
    if slug == ALL:
        st.query_params.pop("category", None)
    else:
        st.query_params["category"] = slug


def _clear_filters() -> None:
    st.session_state[CATEGORY_KEY] = ALL
    st.session_state[SYNCED_URL_KEY] = ALL
    st.session_state["shop_in_stock_only"] = False
    st.query_params.pop("category", None)


# ---------------------------------------------------------------------------
# Sort and stock filter (US-04)
# ---------------------------------------------------------------------------
def _sort_and_stock_controls() -> tuple[str, bool]:
    sort_col, stock_col, _ = st.columns([2, 2, 4], vertical_alignment="bottom")
    with sort_col:
        sort_key = st.selectbox(
            "Sort by",
            options=list(SORT_OPTIONS),
            index=list(SORT_OPTIONS).index(DEFAULT_SORT),
            format_func=SORT_OPTIONS.__getitem__,
            key="shop_sort",
        )
    with stock_col:
        in_stock_only = st.toggle("In stock only", key="shop_in_stock_only")
    return sort_key, in_stock_only
