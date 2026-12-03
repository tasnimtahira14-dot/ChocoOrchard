"""S7 — Order confirmation (US-19).

Shows the order returned by place_order(). Calm on purpose: no balloons or game
rewards for buying (US-19 AC2, doc 02 S7).
"""

from __future__ import annotations

import streamlit as st

from app.models.order import OrderConfirmation
from app.routes import pages
from app.utils.formatting import format_price
from app.views.checkout import LAST_ORDER_KEY


def render() -> None:
    order: OrderConfirmation | None = st.session_state.get(LAST_ORDER_KEY)
    if order is None:
        st.title("Order confirmation")
        st.info("There's no recent order to show.", icon=":material/receipt_long:")
        if st.button("Shop all flavors", type="primary", icon=":material/storefront:"):
            st.switch_page(pages().shop)
        return

    st.success("Thank you! Your order is confirmed.", icon=":material/check_circle:")
    st.title("Order confirmed")

    st.markdown("**Order number**")
    st.code(order.order_number, language=None)  # easy to copy
    st.caption(f"Placed on {order.created_at.strftime('%d %B %Y, %H:%M')} (UTC) · Status: Placed")

    items_col, delivery_col = st.columns([3, 2], gap="large")
    with items_col, st.container(border=True):
        st.subheader("Items")
        st.dataframe(
            [
                {
                    "Chocolate": item.product_name,
                    "Price": format_price(item.unit_price),
                    "Quantity": item.quantity,
                    "Line total": format_price(item.line_total),
                }
                for item in order.items
            ],
            hide_index=True,
            width="stretch",
        )
        st.markdown("Shipping: **Free (demo)**")
        st.markdown(f"### Total: {format_price(order.total)}")
        st.caption("Demo — not charged.")

    with delivery_col, st.container(border=True):
        st.subheader("Delivery")
        st.markdown(f"**{order.customer_name}**")
        st.text(order.delivery_address)
        if order.special_instructions:
            st.markdown("**Special instructions**")
            st.text(order.special_instructions)

    if st.button("Continue shopping", type="primary", icon=":material/storefront:"):
        st.switch_page(pages().shop)
