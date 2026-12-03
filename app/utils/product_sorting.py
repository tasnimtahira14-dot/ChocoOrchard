"""Sorting and filtering for the Shop grid (US-03, US-04). Pure functions, no Streamlit."""

from __future__ import annotations

from collections.abc import Iterable

from app.models.catalog import Product

# Keys are stored in the URL/session; labels are what the shopper sees (US-04 AC1).
SORT_OPTIONS: dict[str, str] = {
    "name_asc": "Name A→Z",
    "price_asc": "Price low→high",
    "price_desc": "Price high→low",
}
DEFAULT_SORT = "name_asc"


def sort_products(products: Iterable[Product], sort_key: str) -> list[Product]:
    """Return a new sorted list. Ties are broken by name so the order is stable.

    An unknown key falls back to Name A→Z rather than failing.
    """
    items = list(products)
    if sort_key == "price_asc":
        return sorted(items, key=lambda p: (p.price, p.name.lower()))
    if sort_key == "price_desc":
        return sorted(items, key=lambda p: (-p.price, p.name.lower()))
    return sorted(items, key=lambda p: p.name.lower())


def only_in_stock(products: Iterable[Product]) -> list[Product]:
    """Products the shopper can add to the cart right now."""
    return [p for p in products if p.can_add_to_cart]
