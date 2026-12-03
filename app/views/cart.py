"""S5 — Cart (US-10, US-11, US-12).

Every time this page opens, stock and prices are read fresh from the database
(US-12 AC2). Lines that can't be bought are marked and left out of the total.
"""

from __future__ import annotations

import streamlit as st

from app.components.product_card import flavor_tag_html
from app.components.states import catalog_error
from app.routes import pages
from app.services import cart
from app.services.catalog_service import CatalogUnavailableError, get_products_by_ids
from app.utils.formatting import format_price, plural


def render() -> None:
    st.title("Your cart")

    items = cart.get_items()
    if not items:
        _empty_cart()
        return

    try:
        with st.spinner("Checking stock and prices…"):
            products = get_products_by_ids(list(items))
    except CatalogUnavailableError as error:
        catalog_error(str(error))
        return

    lines = cart.build_cart_lines(items, products)
    # Quantities lowered to fit current stock are saved back to the cart.
    for line in lines:
        if line.capped_from is not None:
            cart.set_quantity(line.product_id, line.quantity)

    st.info("No payment is taken — this is a demo store.", icon=":material/info:")

    lines_col, summary_col = st.columns([3, 2], gap="large")
    with lines_col:
        for line in lines:
            _cart_line(line)
    with summary_col:
        _summary(lines)


def _empty_cart() -> None:
    # US-11 AC2
    st.info("Your cart is empty.", icon=":material/shopping_cart:")
    if st.button("Shop all flavors", type="primary", icon=":material/storefront:"):
        st.switch_page(pages().shop)


def _cart_line(line: cart.CartLine) -> None:
    with st.container(border=True):
        info_col, qty_col, total_col = st.columns([3, 2, 1], vertical_alignment="center")

        with info_col:
            st.markdown(f"**{line.name}**")
            if line.product is not None:
                st.markdown(
                    f"{flavor_tag_html(line.product.flavor)} "
                    f"{format_price(line.product.price)} each",
                    unsafe_allow_html=True,
                )

        with qty_col:
            if line.can_buy:
                key = f"cart-qty-{line.product_id}"
                # Keep the box in step with the cart (it may have changed on another page).
                st.session_state[key] = line.quantity
                st.number_input(
                    "Quantity",
                    min_value=1,
                    max_value=line.max_quantity,
                    step=1,
                    key=key,
                    on_change=_on_quantity_change,
                    args=(line.product_id, key),
                    help=f"Up to {line.max_quantity} for this flavor",
                )
            elif line.status == "out_of_stock":
                st.markdown(":red[**Out of stock — check back later**]")
            else:
                st.markdown(":red[**No longer available**]")

        with total_col:
            if line.can_buy:
                st.markdown(f"**{format_price(line.line_total)}**")
            st.button(
                "Remove",
                key=f"cart-remove-{line.product_id}",
                icon=":material/delete:",
                type="tertiary",
                on_click=cart.remove,
                args=(line.product_id,),
                help=f"Remove {line.name} from your cart",
            )

        # US-12 AC1: tell the shopper when we lowered the quantity, and why.
        if line.capped_from is not None and line.product is not None:
            st.warning(
                f"{cart.limit_message(line.product.stock_quantity)}, so we changed your "
                f"quantity from {line.capped_from} to {line.quantity}.",
                icon=":material/inventory_2:",
            )
        elif line.status == "low_stock" and line.product is not None:
            st.caption(f"Only {line.product.stock_quantity} left")
        elif not line.can_buy:
            st.caption("This line is not included in your total.")


def _on_quantity_change(product_id: int, key: str) -> None:
    cart.set_quantity(product_id, int(st.session_state[key]))


def _summary(lines: list[cart.CartLine]) -> None:
    buyable = [line for line in lines if line.can_buy]
    count = sum(line.quantity for line in buyable)
    with st.container(border=True):
        st.subheader("Order summary")
        st.markdown(
            f"Subtotal ({plural(count, 'item')}): **{format_price(cart.cart_total(lines))}**"
        )
        st.markdown("Shipping: **Free (demo)**")
        st.markdown(f"### Total: {format_price(cart.cart_total(lines))}")

        blocked = len(buyable) != len(lines)
        if blocked:
            st.warning(
                "Remove the items that are out of stock or no longer available to continue.",
                icon=":material/warning:",
            )
        if st.button(
            "Checkout",
            type="primary",
            icon=":material/arrow_forward:",
            width="stretch",
            disabled=blocked or not buyable,
        ):
            st.switch_page(pages().checkout)
        if st.button("Continue shopping", icon=":material/storefront:", width="stretch"):
            st.switch_page(pages().shop)
