"""The app's pages, shared by navigation and by links between pages.

Views need page objects for `st.switch_page`, and the entry point needs them for
`st.navigation`. Building them in one function (instead of at import time) avoids
a circular import: views import this module, and this module imports the views
only when `pages()` is called.

Not cached on purpose: a page object remembers whether it may run in the current
script run, so sharing one object between visitors could clash. Streamlit matches
pages by their url path, so a fresh object each call works for `st.switch_page`.
"""

from __future__ import annotations

from dataclasses import dataclass

import streamlit as st
from streamlit.navigation.page import StreamlitPage


@dataclass(frozen=True)
class Pages:
    home: StreamlitPage
    shop: StreamlitPage
    cart: StreamlitPage
    checkout: StreamlitPage
    confirmation: StreamlitPage

    def all(self) -> list[StreamlitPage]:
        return [self.home, self.shop, self.cart, self.checkout, self.confirmation]


def pages(cart_count: int = 0) -> Pages:
    """All pages. `cart_count` only changes the "Cart (3)" label in the navigation."""
    from app.views import cart, checkout, home, order_confirmation, shop

    cart_title = f"Cart ({cart_count})" if cart_count else "Cart"
    return Pages(
        home=st.Page(home.render, title="Home", icon=":material/home:", default=True),
        shop=st.Page(shop.render, title="Shop", icon=":material/storefront:", url_path="shop"),
        cart=st.Page(
            cart.render, title=cart_title, icon=":material/shopping_cart:", url_path="cart"
        ),
        # Reached through buttons, not the menu, so hidden from the navigation bar.
        checkout=st.Page(
            checkout.render,
            title="Checkout",
            icon=":material/local_shipping:",
            url_path="checkout",
            visibility="hidden",
        ),
        confirmation=st.Page(
            order_confirmation.render,
            title="Order confirmed",
            icon=":material/check_circle:",
            url_path="order-confirmation",
            visibility="hidden",
        ),
    )
