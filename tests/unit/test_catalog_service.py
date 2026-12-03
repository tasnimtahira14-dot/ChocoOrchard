"""Unit tests for the catalog service and models (US-01, US-02).

No database is needed: a small fake Supabase client records which query was built
and returns canned rows. Database security rules are tested separately in
supabase/tests/catalog_rls_test.sql.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from app.models.catalog import CategorySummary, Product
from app.services import catalog_service

# ---------------------------------------------------------------------------
# Test helpers
# ---------------------------------------------------------------------------


class FakeQuery:
    """Pretends to be a Supabase query builder and remembers every call."""

    def __init__(self, table: str, rows: list[dict[str, Any]]):
        self.table = table
        self.rows = rows
        self.calls: list[tuple[str, tuple[Any, ...]]] = []

    def _record(self, name: str, *args: Any) -> FakeQuery:
        self.calls.append((name, args))
        return self

    def select(self, *args: Any) -> FakeQuery:
        return self._record("select", *args)

    def eq(self, *args: Any) -> FakeQuery:
        return self._record("eq", *args)

    def order(self, *args: Any) -> FakeQuery:
        return self._record("order", *args)

    def in_(self, *args: Any) -> FakeQuery:
        return self._record("in_", *args)

    def limit(self, *args: Any) -> FakeQuery:
        return self._record("limit", *args)

    def execute(self) -> Any:
        return type("Response", (), {"data": self.rows})()


class FakeClient:
    def __init__(self, rows: list[dict[str, Any]]):
        self.rows = rows
        self.queries: list[FakeQuery] = []

    def table(self, name: str) -> FakeQuery:
        query = FakeQuery(name, self.rows)
        self.queries.append(query)
        return query


def product_row(**overrides: Any) -> dict[str, Any]:
    row = {
        "id": 1,
        "sku": "CO-MAN",
        "name": "Mango Delight",
        "flavor": "Mango",
        "short_description": "Mango-shaped shell, chocolate mousse and a mango purée center.",
        "price": 6.99,
        "stock_quantity": 50,
        "image_path": "products/mango.webp",
        "image_alt": "Mango-shaped chocolate with a yellow-orange shell",
        "allergens": ["Milk", "Soy"],
        "is_staff_pick": True,
        "categories": {"slug": "tropical", "name": "Tropical"},
    }
    row.update(overrides)
    return row


CATEGORY_ROWS = [
    {
        "id": 1,
        "slug": "berries",
        "name": "Berries",
        "sort_order": 1,
        "product_count": 3,
        "image_path": "categories/berries.webp",
        "image_alt": "Berry chocolates",
    },
    {
        "id": 2,
        "slug": "tropical",
        "name": "Tropical",
        "sort_order": 2,
        "product_count": 3,
        "image_path": None,
        "image_alt": None,
    },
]


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------


def test_product_from_row_reads_embedded_category_and_exact_price():
    product = Product.from_row(product_row())

    assert product.category_slug == "tropical"
    assert product.category_name == "Tropical"
    # Money must be exact: Decimal("6.99"), not a float with rounding noise.
    assert product.price == Decimal("6.99")
    assert product.allergens == ("Milk", "Soy")


@pytest.mark.parametrize(
    ("stock", "expected", "can_add"),
    [
        (50, "in_stock", True),
        (11, "in_stock", True),
        (10, "low_stock", True),
        (1, "low_stock", True),
        (0, "out_of_stock", False),
    ],
)
def test_availability_uses_real_stock_and_threshold_of_10(stock, expected, can_add):
    product = Product.from_row(product_row(stock_quantity=stock))

    assert product.availability == expected
    assert product.can_add_to_cart is can_add


def test_category_summary_from_row_allows_missing_image():
    category = CategorySummary.from_row(CATEGORY_ROWS[1])

    assert category.image_path is None
    assert category.product_count == 3


# ---------------------------------------------------------------------------
# Queries: check the right filters are sent to Supabase
# ---------------------------------------------------------------------------


def test_query_products_filters_active_and_category_and_sorts_by_name():
    client = FakeClient([product_row()])

    catalog_service._query_products(client, "berries")

    query = client.queries[0]
    assert query.table == "products"
    assert ("eq", ("is_active", True)) in query.calls
    assert ("eq", ("categories.slug", "berries")) in query.calls
    assert ("order", ("name",)) in query.calls


def test_query_products_without_category_has_no_category_filter():
    client = FakeClient([])

    catalog_service._query_products(client, None)

    eq_columns = [args[0] for name, args in client.queries[0].calls if name == "eq"]
    assert eq_columns == ["is_active"]


def test_query_staff_picks_filters_and_limits():
    client = FakeClient([])

    catalog_service._query_staff_picks(client, 4)

    calls = client.queries[0].calls
    assert ("eq", ("is_staff_pick", True)) in calls
    assert ("eq", ("is_active", True)) in calls
    assert ("limit", (4,)) in calls


def test_query_categories_reads_view_in_display_order():
    client = FakeClient(CATEGORY_ROWS)

    rows = catalog_service._query_categories(client)

    assert client.queries[0].table == "category_summaries"
    assert client.queries[0].calls[1] == ("order", ("sort_order",))
    assert rows == CATEGORY_ROWS


# ---------------------------------------------------------------------------
# Public functions (cached loaders replaced with simple fakes)
# ---------------------------------------------------------------------------


def test_list_products_cleans_the_slug(monkeypatch):
    seen: list[str | None] = []
    monkeypatch.setattr(
        catalog_service, "_load_products", lambda slug: seen.append(slug) or [product_row()]
    )

    products = catalog_service.list_products("  Berries ")

    assert seen == ["berries"]
    assert products[0].name == "Mango Delight"


def test_get_category_finds_by_slug_or_returns_none(monkeypatch):
    monkeypatch.setattr(catalog_service, "_load_categories", lambda: CATEGORY_ROWS)

    assert catalog_service.get_category("BERRIES").name == "Berries"
    assert catalog_service.get_category("kiwi") is None


def test_list_staff_picks_with_zero_limit_skips_the_database(monkeypatch):
    def must_not_be_called(limit):
        raise AssertionError("database should not be called")

    monkeypatch.setattr(catalog_service, "_load_staff_picks", must_not_be_called)

    assert catalog_service.list_staff_picks(0) == []


def test_database_errors_become_a_friendly_error(monkeypatch):
    def broken():
        raise ConnectionError("network down: details for developers only")

    monkeypatch.setattr(catalog_service, "_load_categories", broken)

    with pytest.raises(catalog_service.CatalogUnavailableError) as raised:
        catalog_service.list_categories()

    # The user-facing message must not leak technical details (NFR-SEC-20).
    assert "network" not in str(raised.value)


def test_image_url_returns_none_for_missing_path():
    assert catalog_service.image_url(None) is None
    assert catalog_service.image_url("") is None
