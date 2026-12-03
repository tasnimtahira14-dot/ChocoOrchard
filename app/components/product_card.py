"""Product card and image box, shared by Home (Staff picks) and Shop (doc 02 S2).

The card shows: image, flavor tag, name, price, "Contains: ..." line, a stock label
only when stock is 10 or less, and an **Add to cart** button that is disabled when
the product is out of stock (US-03 AC1, US-08 AC2).
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from html import escape

import streamlit as st

from app.components.theme import flavor_colors
from app.models.catalog import Product
from app.services.catalog_service import image_url
from app.utils.formatting import allergen_line, format_price, stock_label

AddToCart = Callable[[Product], None]


def media_box_html(
    *, url: str | None, alt: str, label: str, background: str, text_color: str
) -> str:
    """HTML for a square image with a colored fallback.

    The label sits on a colored square; the image is drawn on top as a CSS background.
    If the image file isn't uploaded yet (the seed only sets paths), the browser
    simply draws nothing and the colored square with the label stays visible —
    no broken-image icon.
    """
    image_layer = ""
    if url and url.startswith(("https://", "http://")):
        image_layer = (
            f'<div class="co-media-img" role="img" aria-label="{escape(alt)}" '
            f"style=\"background-image: url('{escape(url)}')\"></div>"
        )
    return (
        f'<div class="co-media" style="background:{background};color:{text_color}">'
        f'<span class="co-media-label" aria-hidden="true">{escape(label)}</span>'
        f"{image_layer}</div>"
    )


def flavor_tag_html(flavor: str) -> str:
    background, text = flavor_colors(flavor)
    return (
        f'<span class="co-tag" style="background:{background};color:{text}">{escape(flavor)}</span>'
    )


def badge_html(text: str) -> str:
    """Leaf-green pill, e.g. 'Staff pick' or '3 flavors'."""
    return f'<span class="co-badge">{escape(text)}</span>'


def product_card(product: Product, *, on_add_to_cart: AddToCart, key_prefix: str) -> None:
    """Draw one product card inside a bordered container.

    `key_prefix` keeps button keys unique when the same product appears twice on
    one page (for example in Staff picks and in a grid).
    """
    background, text_color = flavor_colors(product.flavor)
    with st.container(border=True):
        st.markdown(
            media_box_html(
                url=image_url(product.image_path),
                alt=product.image_alt,
                label=product.flavor,
                background=background,
                text_color=text_color,
            ),
            unsafe_allow_html=True,
        )

        tags = flavor_tag_html(product.flavor)
        if product.is_staff_pick:
            tags += badge_html("Staff pick")
        st.markdown(tags, unsafe_allow_html=True)

        details = [
            f'<div class="co-card-title">{escape(product.name)}</div>',
            f'<div class="co-price">{format_price(product.price)}</div>',
        ]
        allergens = allergen_line(product.allergens)
        if allergens:
            details.append(f'<div class="co-small">{escape(allergens)}</div>')
        stock = stock_label(product.stock_quantity)
        if stock:
            css = "co-stock-out" if product.stock_quantity <= 0 else "co-stock-low"
            details.append(f'<div class="{css}">{escape(stock)}</div>')
        st.markdown("".join(details), unsafe_allow_html=True)

        st.button(
            "Add to cart",
            key=f"{key_prefix}-add-{product.id}",
            type="primary",
            icon=":material/add_shopping_cart:",
            disabled=not product.can_add_to_cart,
            help=None if product.can_add_to_cart else "Out of stock — check back later",
            on_click=on_add_to_cart,
            args=(product,),
            width="stretch",
        )


def product_grid(
    products: Sequence[Product],
    *,
    on_add_to_cart: AddToCart,
    key_prefix: str,
    columns: int = 4,
) -> None:
    """Products in rows of `columns`. Streamlit stacks the columns on phones."""
    for start in range(0, len(products), columns):
        row = st.columns(columns, gap="medium")
        for column, product in zip(row, products[start : start + columns], strict=False):
            with column:
                product_card(product, on_add_to_cart=on_add_to_cart, key_prefix=key_prefix)
