"""S6 — Checkout without payment (US-15, US-16, US-17, US-18).

The form collects name, delivery address and special instructions. There are no
card or payment fields anywhere (US-15 AC1). The order itself is created by the
database function place_order(), which re-checks stock and deducts it.

Differences from doc 01 US-14, until sign-in and the full form are built:
guests may check out, and email/phone/city/postal code are not collected.
"""

from __future__ import annotations

import uuid

import streamlit as st

from app.models.order import (
    ADDRESS_MAX,
    INSTRUCTIONS_MAX,
    NAME_MAX,
    CheckoutDetails,
    StockProblem,
    validate_checkout,
)
from app.routes import pages
from app.services import cart
from app.services.catalog_service import (
    CatalogUnavailableError,
    clear_catalog_cache,
    get_products_by_ids,
)
from app.services.order_service import CheckoutInputError, OrderServiceError, place_order
from app.utils.formatting import format_price

CHECKOUT_KEY = "checkout_idempotency_key"  # one key per checkout (US-17 AC3)
LAST_ORDER_KEY = "last_order"  # read by the confirmation page


def render() -> None:
    st.title("Checkout")
    st.caption("Cart → **Details** → Confirmation")
    # US-15 AC2
    st.info("Demo checkout — no payment or card needed.", icon=":material/money_off:")

    items = cart.get_items()
    if not items:
        st.info("Your cart is empty, so there's nothing to check out yet.")
        if st.button("Shop all flavors", type="primary", icon=":material/storefront:"):
            st.switch_page(pages().shop)
        return

    try:
        products = get_products_by_ids(list(items))
    except CatalogUnavailableError as error:
        st.error(f"{error} Please try again.", icon=":material/cloud_off:")
        return

    lines = cart.build_cart_lines(items, products)
    if any(not line.can_buy or line.capped_from is not None for line in lines):
        st.warning(
            "Some items in your cart changed (stock or availability). "
            "Please check your cart before placing the order.",
            icon=":material/inventory_2:",
        )
        if st.button("Back to cart", type="primary", icon=":material/shopping_cart:"):
            st.switch_page(pages().cart)
        return

    form_col, summary_col = st.columns([3, 2], gap="large")
    with summary_col:
        _order_summary(lines)
    with form_col:
        _checkout_form(lines)


def _order_summary(lines: list[cart.CartLine]) -> None:
    with st.container(border=True):
        st.subheader("Your order")
        for line in lines:
            st.markdown(f"{line.quantity} × {line.name} — **{format_price(line.line_total)}**")
        st.markdown("Shipping: **Free (demo)**")
        st.markdown(f"### Total: {format_price(cart.cart_total(lines))}")
        st.caption("Final prices are confirmed by the store when you place the order.")


def _checkout_form(lines: list[cart.CartLine]) -> None:
    if CHECKOUT_KEY not in st.session_state:
        st.session_state[CHECKOUT_KEY] = str(uuid.uuid4())

    st.subheader("Delivery details")
    st.caption(":material/info: This is a demo — please use made-up details, not your real ones.")

    with st.form("checkout-form"):
        name = st.text_input("Name", max_chars=NAME_MAX, placeholder="e.g. Sam Demo")
        name_error = st.empty()
        address = st.text_area(
            "Delivery address",
            max_chars=ADDRESS_MAX,
            placeholder="e.g. 1 Example Street, Demo Town",
            height=100,
        )
        address_error = st.empty()
        instructions = st.text_area(
            "Special instructions (optional)",
            max_chars=INSTRUCTIONS_MAX,
            placeholder="e.g. Please leave the parcel at the door",
            height=80,
        )
        instructions_error = st.empty()
        submitted = st.form_submit_button(
            "Place order", type="primary", icon=":material/check:", width="stretch"
        )

    if not submitted:
        return

    details = CheckoutDetails(name, address, instructions)
    errors = validate_checkout(details)
    if errors:
        # US-14 AC3: errors next to each field; the order is not placed.
        for field, slot in (
            ("customer_name", name_error),
            ("delivery_address", address_error),
            ("special_instructions", instructions_error),
        ):
            if field in errors:
                slot.error(errors[field], icon=":material/error:")
        return

    _submit_order(details, lines)


def _submit_order(details: CheckoutDetails, lines: list[cart.CartLine]) -> None:
    try:
        with st.spinner("Placing your order…"):
            result = place_order(
                details,
                [(line.product_id, line.quantity) for line in lines],
                st.session_state[CHECKOUT_KEY],
            )
    except CheckoutInputError as error:
        st.error(str(error), icon=":material/error:")
        return
    except OrderServiceError as error:
        st.error(f"{error} Please try again.", icon=":material/cloud_off:")
        return

    if not result.placed:
        _show_stock_problems(result.problems, lines)
        return

    # Success: empty the cart only now (US-17 AC2), forget the old key, and refresh
    # the cached catalog so product cards show the lower stock.
    cart.clear()
    del st.session_state[CHECKOUT_KEY]
    clear_catalog_cache()
    st.session_state[LAST_ORDER_KEY] = result.order
    st.switch_page(pages().confirmation)


def _show_stock_problems(problems: tuple[StockProblem, ...], lines: list[cart.CartLine]) -> None:
    """US-16 AC1: name each short item and how many remain. No order was created."""
    names = {line.product_id: line.name for line in lines}
    messages = [p.message(names.get(p.product_id, "An item")) for p in problems]
    st.error(
        "We couldn't place your order — another shopper may have just bought these:\n\n"
        + "\n".join(f"- {message}" for message in messages)
        + "\n\nPlease update your cart and try again. Nothing was charged or saved.",
        icon=":material/inventory_2:",
    )
    if st.button("Update my cart", icon=":material/shopping_cart:"):
        st.switch_page(pages().cart)
