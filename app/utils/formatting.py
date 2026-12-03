"""Small text helpers shared by storefront pages. No Streamlit here, so they're easy to test."""

from __future__ import annotations

from decimal import Decimal

from app.models.catalog import LOW_STOCK_THRESHOLD


def format_price(price: Decimal) -> str:
    """6.99 -> '$6.99'. Prices are demo values in USD (doc 01 §1.2)."""
    return f"${price:.2f}"


def plural(count: int, word: str) -> str:
    """plural(1, 'flavor') -> '1 flavor'; plural(3, 'flavor') -> '3 flavors'."""
    return f"{count} {word}" if count == 1 else f"{count} {word}s"


def stock_label(stock_quantity: int) -> str | None:
    """Stock text for a product card, or None when nothing should be shown.

    From real stock only (doc 02 §4.2): "Only N left" when stock is 1..10,
    "Out of stock" at 0, and nothing when there is plenty.
    """
    if stock_quantity <= 0:
        return "Out of stock"
    if stock_quantity <= LOW_STOCK_THRESHOLD:
        return f"Only {stock_quantity} left"
    return None


def allergen_line(allergens: tuple[str, ...]) -> str | None:
    """('Milk', 'Soy') -> 'Contains: Milk, Soy'. None if the product lists no allergens."""
    if not allergens:
        return None
    return "Contains: " + ", ".join(allergens)
