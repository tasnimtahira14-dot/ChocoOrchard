"""The shopping cart, kept in the visitor's session (US-10, US-11, US-12).

Two parts:
1. Pure functions (no Streamlit): quantity limits and `build_cart_lines`, which
   checks each cart line against FRESH product data. Easy to unit-test.
2. Session helpers: read and change the cart stored in `st.session_state`.
   Each browser tab/session has its own cart; nothing is shared between visitors.

The cart stores only product id, a name (so a hidden product can still be named)
and quantity. Prices and stock are always re-read from the database when the cart
or checkout opens (US-12 AC2), never trusted from the session.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal
from typing import Literal

import streamlit as st

from app.models.catalog import LOW_STOCK_THRESHOLD, Product

MAX_PER_LINE = 10  # US-08 AC1: at most 10 of one flavor per order
SESSION_KEY = "cart"  # st.session_state["cart"] = {product_id: CartItem}

LineStatus = Literal["ok", "low_stock", "out_of_stock", "unavailable"]


@dataclass(frozen=True)
class CartItem:
    product_id: int
    name: str
    quantity: int


@dataclass(frozen=True)
class CartLine:
    """One cart line checked against current product data."""

    product_id: int
    name: str
    quantity: int
    status: LineStatus
    product: Product | None  # None when the product is hidden or deleted
    capped_from: int | None = None  # the quantity asked for, if it had to be lowered

    @property
    def can_buy(self) -> bool:
        return self.status in ("ok", "low_stock")

    @property
    def line_total(self) -> Decimal:
        if not self.can_buy or self.product is None:
            return Decimal("0.00")
        return self.product.price * self.quantity

    @property
    def max_quantity(self) -> int:
        return max_quantity(self.product.stock_quantity) if self.product else 0


# ---------------------------------------------------------------------------
# 1. Pure functions
# ---------------------------------------------------------------------------
def max_quantity(stock: int) -> int:
    """The most one cart line may hold: the lower of stock and 10 (US-08 AC1)."""
    return max(0, min(stock, MAX_PER_LINE))


def limit_message(stock: int) -> str:
    """Why a quantity was capped: 'Only 5 left' (US-12 AC1) or the per-order limit."""
    if stock <= 0:
        return "Out of stock — check back later"
    if stock < MAX_PER_LINE:
        return f"Only {stock} left"
    return f"You can buy up to {MAX_PER_LINE} of each flavor"


def build_cart_lines(
    items: Mapping[int, CartItem], products: Mapping[int, Product]
) -> list[CartLine]:
    """Check every cart item against fresh product data, in the order items were added.

    `products` should contain only ACTIVE products (that's what RLS returns), so a
    missing id means the product was hidden or deleted.
    """
    lines: list[CartLine] = []
    for item in items.values():
        product = products.get(item.product_id)
        if product is None:
            lines.append(CartLine(item.product_id, item.name, item.quantity, "unavailable", None))
            continue
        if product.stock_quantity <= 0:
            lines.append(
                CartLine(item.product_id, product.name, item.quantity, "out_of_stock", product)
            )
            continue
        allowed = max_quantity(product.stock_quantity)
        quantity = min(item.quantity, allowed)
        status: LineStatus = "low_stock" if product.stock_quantity <= LOW_STOCK_THRESHOLD else "ok"
        lines.append(
            CartLine(
                product.id,
                product.name,
                quantity,
                status,
                product,
                capped_from=item.quantity if quantity < item.quantity else None,
            )
        )
    return lines


def cart_total(lines: list[CartLine]) -> Decimal:
    """Total of the lines that can be bought; unavailable lines are left out (US-12 AC2)."""
    return sum((line.line_total for line in lines), Decimal("0.00"))


# ---------------------------------------------------------------------------
# 2. Session helpers
# ---------------------------------------------------------------------------
def _cart() -> dict[int, CartItem]:
    if SESSION_KEY not in st.session_state:
        st.session_state[SESSION_KEY] = {}
    return st.session_state[SESSION_KEY]


def get_items() -> dict[int, CartItem]:
    """A copy of the cart, in the order items were added."""
    return dict(_cart())


def item_count() -> int:
    """Number of chocolates in the cart, for the 'Cart (3)' label (US-10 AC1)."""
    return sum(item.quantity for item in _cart().values())


def add(product: Product, quantity: int = 1) -> tuple[int, str | None]:
    """Add `quantity` of a product (US-10 AC2: adding again raises the quantity).

    Returns (quantity now in the cart, message if it had to be capped).
    Stock here comes from the product card, which may be up to a minute old; the
    cart page and place_order() check again with fresh data.
    """
    cart = _cart()
    current = cart[product.id].quantity if product.id in cart else 0
    allowed = max_quantity(product.stock_quantity)
    wanted = current + quantity
    new_quantity = min(wanted, allowed)
    if new_quantity <= 0:
        return 0, limit_message(product.stock_quantity)
    cart[product.id] = CartItem(product.id, product.name, new_quantity)
    return new_quantity, None if new_quantity == wanted else limit_message(product.stock_quantity)


def set_quantity(product_id: int, quantity: int) -> None:
    """Change a line's quantity; 0 or less removes it. Callers cap it to stock first."""
    cart = _cart()
    if product_id not in cart:
        return
    if quantity <= 0:
        del cart[product_id]
    else:
        cart[product_id] = CartItem(product_id, cart[product_id].name, quantity)


def remove(product_id: int) -> None:
    _cart().pop(product_id, None)


def clear() -> None:
    """Empty the cart — only after an order succeeds (US-17 AC2)."""
    _cart().clear()
