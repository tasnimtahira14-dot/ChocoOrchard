"""Unit tests for the storefront helpers used by Home and Shop (US-01 – US-04)."""

from __future__ import annotations

from decimal import Decimal

import pytest

from app.components.product_card import media_box_html
from app.components.theme import flavor_colors
from app.models.catalog import Product
from app.utils.formatting import allergen_line, format_price, plural, stock_label
from app.utils.product_sorting import only_in_stock, sort_products


def make_product(name: str, price: str, stock: int = 20, flavor: str = "Mango") -> Product:
    return Product(
        id=abs(hash(name)) % 10_000,
        sku=f"CO-{name[:3].upper()}",
        name=name,
        flavor=flavor,
        category_slug="tropical",
        category_name="Tropical",
        short_description="Demo",
        price=Decimal(price),
        stock_quantity=stock,
        image_path="products/x.webp",
        image_alt="Demo image",
        allergens=("Milk", "Soy"),
        is_staff_pick=False,
    )


# --- formatting --------------------------------------------------------------
def test_format_price_always_two_decimals():
    assert format_price(Decimal("6.99")) == "$6.99"
    assert format_price(Decimal("7")) == "$7.00"


@pytest.mark.parametrize(
    ("count", "expected"), [(1, "1 flavor"), (3, "3 flavors"), (0, "0 flavors")]
)
def test_plural(count, expected):
    assert plural(count, "flavor") == expected


@pytest.mark.parametrize(
    ("stock", "expected"),
    [(0, "Out of stock"), (1, "Only 1 left"), (8, "Only 8 left"), (10, "Only 10 left"), (11, None)],
)
def test_stock_label_uses_real_threshold(stock, expected):
    # Doc 02 §4.2: "Only N left" only when stock <= 10.
    assert stock_label(stock) == expected


def test_allergen_line():
    assert allergen_line(("Milk", "Soy")) == "Contains: Milk, Soy"
    assert allergen_line(()) is None


# --- sorting (US-04) -----------------------------------------------------------
PRODUCTS = [
    make_product("Mango Delight", "6.99"),
    make_product("Banana Bliss", "5.49"),
    make_product("Coconut Cloud", "6.99"),
    make_product("Dragon Fruit Dream", "7.99"),
]


def names(products):
    return [p.name for p in products]


def test_sort_name_a_to_z():
    assert names(sort_products(PRODUCTS, "name_asc")) == [
        "Banana Bliss",
        "Coconut Cloud",
        "Dragon Fruit Dream",
        "Mango Delight",
    ]


def test_sort_price_low_to_high_breaks_ties_by_name():
    assert names(sort_products(PRODUCTS, "price_asc")) == [
        "Banana Bliss",
        "Coconut Cloud",
        "Mango Delight",
        "Dragon Fruit Dream",
    ]


def test_sort_price_high_to_low():
    assert names(sort_products(PRODUCTS, "price_desc"))[0] == "Dragon Fruit Dream"
    assert names(sort_products(PRODUCTS, "price_desc"))[-1] == "Banana Bliss"


def test_unknown_sort_key_falls_back_to_name():
    assert names(sort_products(PRODUCTS, "nope")) == names(sort_products(PRODUCTS, "name_asc"))


def test_only_in_stock_drops_out_of_stock():
    products = [make_product("Green Apple Crisp", "5.99", stock=0), make_product("Peach", "6.49")]
    assert names(only_in_stock(products)) == ["Peach"]


# --- theme and HTML ------------------------------------------------------------
def test_flavor_colors_ignore_case():
    # The seed spells it "Dragon fruit"; the docs spell it "Dragon Fruit".
    assert flavor_colors("Dragon fruit") == flavor_colors("Dragon Fruit")
    assert flavor_colors("Cherry")[1] == "#FFFFFF"  # dark tag needs white text


def test_media_box_escapes_text_and_skips_bad_urls():
    html = media_box_html(
        url="javascript:alert(1)",
        alt='"><script>',
        label="<b>Mango</b>",
        background="#fff",
        text_color="#000",
    )
    assert "<b>" not in html
    assert "javascript:" not in html
    assert "co-media-img" not in html  # no image layer, just the colored fallback


def test_media_box_includes_image_layer_for_https_url():
    html = media_box_html(
        url="https://example.supabase.co/storage/v1/object/public/product-images/products/mango.webp",
        alt="Mango chocolate",
        label="Mango",
        background="#FFB347",
        text_color="#2B1D14",
    )
    assert "co-media-img" in html
    assert 'aria-label="Mango chocolate"' in html
