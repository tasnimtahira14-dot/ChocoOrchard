"""Button callbacks that change the cart and tell the shopper what happened."""

from __future__ import annotations

import streamlit as st

from app.models.catalog import Product
from app.services import cart


def add_to_cart(product: Product) -> None:
    """Used by every Add to cart button (US-10 AC1: toast + header count).

    Runs as an on_click callback, so the whole page — including the "Cart (n)"
    label in the navigation — redraws with the new count right after.
    """
    quantity, limit = cart.add(product)
    if quantity == 0:
        st.toast(f"{product.name}: {limit}", icon=":material/block:")
    elif limit:
        # US-12 AC1: quantity stays at the limit and the message says why.
        st.toast(
            f"{product.name}: {limit}. You have {quantity} in your cart.", icon=":material/info:"
        )
    else:
        st.toast(f"Added to your cart — {product.name}", icon=":material/shopping_cart:")
