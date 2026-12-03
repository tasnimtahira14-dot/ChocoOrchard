"""Catalog service: categories and products for the storefront.

Stories: US-01 Home page (category tiles, Staff picks), US-02 Browse by category,
and US-12 AC2 (fresh product data for the cart).
Pages call these functions; they never call Supabase directly (NFR-MAINT-01).

Three layers in this file, from bottom to top:
1. _query_*  : build and run one Supabase query, return raw rows (easy to unit-test).
2. _load_*   : cached wrappers around _query_* (public data only — NFR-PERF-05, NFR-SEC-22).
3. public functions : turn rows into dataclasses and handle errors.
"""

from __future__ import annotations

import logging
from typing import Any

import streamlit as st
from supabase import Client

from app.models.catalog import CategorySummary, Product
from app.services.supabase_client import get_public_client, get_storage_bucket

logger = logging.getLogger(__name__)

# Catalog data is the same for every visitor, so it can be cached briefly.
CATALOG_CACHE_SECONDS = 60
STAFF_PICKS_LIMIT = 4

# Columns for a product card, plus the category embedded through the foreign key.
# "categories!inner(...)" means: join categories and drop products without one.
PRODUCT_CARD_COLUMNS = (
    "id, sku, name, flavor, short_description, price, stock_quantity, "
    "image_path, image_alt, allergens, is_staff_pick, "
    "categories!inner(slug, name)"
)
CATEGORY_COLUMNS = "id, slug, name, sort_order, image_path, image_alt, product_count"

Row = dict[str, Any]


class CatalogUnavailableError(RuntimeError):
    """The catalog could not be loaded. Pages show a friendly message (doc 02 S16)."""


# ---------------------------------------------------------------------------
# 1. Queries (one Supabase call each)
# ---------------------------------------------------------------------------
def _query_categories(client: Client) -> list[Row]:
    # The view counts only products the caller may see (RLS: active products).
    response = (
        client.table("category_summaries")
        .select(CATEGORY_COLUMNS)
        .order("sort_order")
        .order("name")
        .execute()
    )
    return response.data or []


def _query_products(client: Client, category_slug: str | None = None) -> list[Row]:
    query = (
        client.table("products")
        .select(PRODUCT_CARD_COLUMNS)
        # RLS already hides inactive products from shoppers. We filter again on
        # purpose: the owner will be allowed to read inactive products later
        # (US-27), and the storefront must never show them to anyone.
        .eq("is_active", True)
    )
    if category_slug:
        # Filters on the embedded table; works because of categories!inner above.
        query = query.eq("categories.slug", category_slug)
    response = query.order("name").execute()
    return response.data or []


def _query_products_by_ids(client: Client, product_ids: list[int]) -> list[Row]:
    response = (
        client.table("products")
        .select(PRODUCT_CARD_COLUMNS)
        .eq("is_active", True)
        .in_("id", product_ids)
        .execute()
    )
    return response.data or []


def _query_staff_picks(client: Client, limit: int) -> list[Row]:
    response = (
        client.table("products")
        .select(PRODUCT_CARD_COLUMNS)
        .eq("is_active", True)
        .eq("is_staff_pick", True)
        .order("name")
        .limit(limit)
        .execute()
    )
    return response.data or []


# ---------------------------------------------------------------------------
# 2. Cached loaders — public catalog data only. Never cache per-user data here:
#    Streamlit caches are shared by ALL visitors (NFR-SEC-22).
# ---------------------------------------------------------------------------
@st.cache_data(ttl=CATALOG_CACHE_SECONDS, show_spinner=False)
def _load_categories() -> list[Row]:
    return _query_categories(get_public_client())


@st.cache_data(ttl=CATALOG_CACHE_SECONDS, show_spinner=False)
def _load_products(category_slug: str | None) -> list[Row]:
    return _query_products(get_public_client(), category_slug)


@st.cache_data(ttl=CATALOG_CACHE_SECONDS, show_spinner=False)
def _load_staff_picks(limit: int) -> list[Row]:
    return _query_staff_picks(get_public_client(), limit)


def clear_catalog_cache() -> None:
    """Forget cached catalog data. Call after the owner saves a product (NFR-PERF-05)."""
    _load_categories.clear()
    _load_products.clear()
    _load_staff_picks.clear()


# ---------------------------------------------------------------------------
# 3. Public functions used by pages
# ---------------------------------------------------------------------------
def list_categories() -> list[CategorySummary]:
    """All categories in display order, each with its number of active products.

    US-01: "Shop by category" tiles. US-02: category list and product counts.
    """
    try:
        rows = _load_categories()
    except Exception as error:  # noqa: BLE001 - any network/database error becomes one friendly error
        # Log the details for developers; users only see a friendly message (NFR-SEC-20).
        logger.exception("Could not load categories")
        raise CatalogUnavailableError("We can't load the shop right now.") from error
    return [CategorySummary.from_row(row) for row in rows]


def get_category(slug: str) -> CategorySummary | None:
    """One category by its slug (e.g. 'berries'), or None if it doesn't exist.

    US-02 AC2: the page title shows the category name and product count.
    """
    wanted = slug.strip().lower()
    return next((category for category in list_categories() if category.slug == wanted), None)


def list_products(category_slug: str | None = None) -> list[Product]:
    """Active products sorted by name; only one category if a slug is given.

    US-02 AC1: "berries" returns Strawberry, Raspberry and Blueberry only.
    US-03: with no slug, returns every active product.
    """
    slug = category_slug.strip().lower() if category_slug else None
    try:
        rows = _load_products(slug)
    except Exception as error:  # noqa: BLE001 - see list_categories
        logger.exception("Could not load products (category=%s)", slug)
        raise CatalogUnavailableError("We can't load the shop right now.") from error
    return [Product.from_row(row) for row in rows]


def get_products_by_ids(product_ids: list[int]) -> dict[int, Product]:
    """FRESH data for the products in a cart, keyed by id. Not cached on purpose.

    US-12 AC2: stock and prices are re-read every time the cart opens. Hidden or
    deleted products are simply missing from the result (RLS + is_active filter).
    """
    if not product_ids:
        return {}
    try:
        rows = _query_products_by_ids(get_public_client(), sorted(set(product_ids)))
    except Exception as error:  # noqa: BLE001 - see list_categories
        logger.exception("Could not load cart products")
        raise CatalogUnavailableError("We can't load your cart right now.") from error
    products = (Product.from_row(row) for row in rows)
    return {product.id: product for product in products}


def list_staff_picks(limit: int = STAFF_PICKS_LIMIT) -> list[Product]:
    """Owner-chosen Staff picks for the home page (US-01), at most `limit` products."""
    if limit < 1:
        return []
    try:
        rows = _load_staff_picks(limit)
    except Exception as error:  # noqa: BLE001 - see list_categories
        logger.exception("Could not load staff picks")
        raise CatalogUnavailableError("We can't load the shop right now.") from error
    return [Product.from_row(row) for row in rows]


def image_url(image_path: str | None) -> str | None:
    """Public URL for an image stored in the product-images bucket, or None.

    Pages show a placeholder when this returns None (e.g. the image isn't uploaded yet).
    """
    if not image_path:
        return None
    try:
        bucket = get_public_client().storage.from_(get_storage_bucket())
        return bucket.get_public_url(image_path)
    except Exception:  # noqa: BLE001 - a missing image must never break the page
        logger.warning("Could not build image URL for %s", image_path)
        return None
