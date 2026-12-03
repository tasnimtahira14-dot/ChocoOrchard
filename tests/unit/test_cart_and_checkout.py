"""Unit tests for the cart rules and checkout (US-10 – US-12, US-14 – US-19).

No database: the order service is tested with a fake Supabase client. The real
place_order() function is tested in supabase/tests/orders_place_order_test.sql.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest
from postgrest.exceptions import APIError

from app.models.catalog import Product
from app.models.order import CheckoutDetails, PlaceOrderResult, StockProblem, validate_checkout
from app.services import cart, order_service
from app.services.cart import CartItem, build_cart_lines, cart_total, limit_message, max_quantity


def make_product(pid: int, name: str, price: str, stock: int) -> Product:
    return Product(
        id=pid,
        sku=f"CO-{name[:3].upper()}",
        name=name,
        flavor=name.split()[0],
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


MANGO = make_product(1, "Mango Delight", "6.99", 50)
DRAGON = make_product(12, "Dragon Fruit Dream", "7.99", 8)
APPLE = make_product(13, "Green Apple Crisp", "5.99", 0)


# --- quantity limits (US-08 AC1, US-12 AC1) ------------------------------------
@pytest.mark.parametrize(("stock", "expected"), [(0, 0), (5, 5), (10, 10), (50, 10)])
def test_max_quantity_is_lower_of_stock_and_ten(stock, expected):
    assert max_quantity(stock) == expected


def test_limit_message():
    assert limit_message(5) == "Only 5 left"
    assert limit_message(0) == "Out of stock — check back later"
    assert limit_message(50) == "You can buy up to 10 of each flavor"


# --- build_cart_lines (US-12 AC2) ----------------------------------------------
def test_lines_are_checked_against_fresh_data():
    items = {
        1: CartItem(1, "Mango Delight", 2),
        12: CartItem(12, "Dragon Fruit Dream", 9),  # only 8 in stock now
        13: CartItem(13, "Green Apple Crisp", 1),  # sold out since it was added
        5: CartItem(5, "Raspberry Ruby", 1),  # hidden by the owner: not returned
    }
    products = {p.id: p for p in (MANGO, DRAGON, APPLE)}
    lines = {line.product_id: line for line in build_cart_lines(items, products)}

    assert lines[1].status == "ok" and lines[1].quantity == 2
    assert lines[12].status == "low_stock"
    assert lines[12].quantity == 8 and lines[12].capped_from == 9  # US-12 AC1
    assert lines[13].status == "out_of_stock" and not lines[13].can_buy
    assert lines[5].status == "unavailable" and lines[5].name == "Raspberry Ruby"

    # Unavailable lines are left out of the total: 2 x 6.99 + 8 x 7.99
    assert cart_total(list(lines.values())) == Decimal("77.90")


def test_lines_keep_the_order_items_were_added():
    items = {12: CartItem(12, "Dragon Fruit Dream", 1), 1: CartItem(1, "Mango Delight", 1)}
    products = {1: MANGO, 12: DRAGON}
    assert [line.product_id for line in build_cart_lines(items, products)] == [12, 1]


# --- session cart (US-10, US-11) -----------------------------------------------
@pytest.fixture
def session(monkeypatch):
    """Replace st.session_state with a plain dict for these tests."""
    state: dict[str, Any] = {}
    monkeypatch.setattr(cart.st, "session_state", state)
    return state


def test_adding_twice_increases_quantity(session):
    assert cart.add(MANGO) == (1, None)
    assert cart.add(MANGO) == (2, None)  # US-10 AC2
    assert cart.item_count() == 2


def test_adding_stops_at_stock_with_message(session):
    low = make_product(7, "Banana Bliss", "5.49", 2)
    cart.add(low)
    cart.add(low)
    assert cart.add(low) == (2, "Only 2 left")  # US-12 AC1
    assert cart.item_count() == 2


def test_out_of_stock_is_never_added(session):
    assert cart.add(APPLE) == (0, "Out of stock — check back later")
    assert cart.get_items() == {}


def test_set_quantity_remove_and_clear(session):
    cart.add(MANGO)
    cart.add(DRAGON)
    cart.set_quantity(1, 4)
    assert cart.get_items()[1].quantity == 4
    cart.set_quantity(1, 0)  # 0 removes the line
    assert 1 not in cart.get_items()
    cart.remove(12)
    assert cart.get_items() == {}
    cart.add(MANGO)
    cart.clear()
    assert cart.item_count() == 0


# --- checkout form (US-14 AC3) -------------------------------------------------
def test_valid_details_have_no_errors():
    assert validate_checkout(CheckoutDetails("Sam Demo", "1 Example Street", "")) == {}


def test_missing_and_too_long_fields():
    errors = validate_checkout(CheckoutDetails("  ", "", "x" * 501))
    assert errors == {
        "customer_name": "Please enter your name.",
        "delivery_address": "Please enter a delivery address.",
        "special_instructions": "Special instructions can be at most 500 characters.",
    }


def test_spaces_only_name_counts_as_empty():
    assert "customer_name" in validate_checkout(CheckoutDetails("A", "1 Example Street"))


# --- place_order result parsing -------------------------------------------------
PLACED = {
    "status": "placed",
    "already_placed": False,
    "order": {
        "id": 1,
        "order_number": "CO-20261203-0001",
        "created_at": "2026-12-03T10:15:00+00:00",
        "status": "placed",
        "customer_name": "Sam Demo",
        "delivery_address": "1 Example Street",
        "special_instructions": None,
        "total": 21.97,
        "items": [
            {
                "product_id": 1,
                "product_name": "Mango Delight",
                "unit_price": 6.99,
                "quantity": 2,
                "line_total": 13.98,
            },
            {
                "product_id": 12,
                "product_name": "Dragon Fruit Dream",
                "unit_price": 7.99,
                "quantity": 1,
                "line_total": 7.99,
            },
        ],
    },
}


def test_parse_placed_order():
    result = PlaceOrderResult.from_json(PLACED)
    assert result.placed
    assert result.order.order_number == "CO-20261203-0001"
    assert result.order.total == Decimal("21.97")  # exact, not a float
    assert [i.quantity for i in result.order.items] == [2, 1]


def test_parse_stock_problem_and_messages():
    result = PlaceOrderResult.from_json(
        {
            "status": "stock_problem",
            "problems": [
                {
                    "product_id": 1,
                    "name": "Mango Delight",
                    "requested": 3,
                    "available": 1,
                    "reason": "short",
                },
                {
                    "product_id": 13,
                    "name": "Green Apple Crisp",
                    "requested": 1,
                    "available": 0,
                    "reason": "short",
                },
                {
                    "product_id": 5,
                    "name": None,
                    "requested": 1,
                    "available": 0,
                    "reason": "unavailable",
                },
            ],
        }
    )
    assert not result.placed
    assert [p.message("Raspberry Ruby") for p in result.problems] == [
        "Mango Delight: only 1 left.",  # doc 02 S6 wording
        "Green Apple Crisp: out of stock.",
        "Raspberry Ruby: no longer available.",
    ]


def test_unknown_status_is_an_error():
    with pytest.raises(ValueError):
        PlaceOrderResult.from_json({"status": "weird"})


# --- order service ---------------------------------------------------------------
class FakeRpc:
    def __init__(self, data: Any = None, error: Exception | None = None):
        self.data, self.error = data, error
        self.calls: list[tuple[str, dict[str, Any]]] = []

    def rpc(self, name: str, params: dict[str, Any]) -> FakeRpc:
        self.calls.append((name, params))
        return self

    def execute(self) -> Any:
        if self.error:
            raise self.error
        return type("Response", (), {"data": self.data})()


def use_client(monkeypatch, client: FakeRpc) -> FakeRpc:
    monkeypatch.setattr(order_service, "get_public_client", lambda: client)
    return client


def test_place_order_sends_cleaned_details_and_lines(monkeypatch):
    client = use_client(monkeypatch, FakeRpc(data=PLACED))
    result = order_service.place_order(
        CheckoutDetails("  Sam Demo ", " 1 Example Street ", "   "), [(1, 2), (12, 1)], "key-1"
    )
    assert result.placed
    name, params = client.calls[0]
    assert name == "place_order"
    assert params == {
        "p_customer_name": "Sam Demo",
        "p_delivery_address": "1 Example Street",
        "p_special_instructions": None,  # blank becomes null
        "p_items": [{"product_id": 1, "quantity": 2}, {"product_id": 12, "quantity": 1}],
        "p_idempotency_key": "key-1",
    }


def test_invalid_input_from_database_becomes_friendly_error(monkeypatch):
    error = APIError({"code": "22023", "message": "Your cart is empty."})
    use_client(monkeypatch, FakeRpc(error=error))
    with pytest.raises(order_service.CheckoutInputError, match="Your cart is empty."):
        order_service.place_order(CheckoutDetails("Sam", "1 Example St"), [], "key-2")


def test_other_database_errors_hide_details(monkeypatch):
    error = APIError({"code": "42501", "message": "permission denied for table orders"})
    use_client(monkeypatch, FakeRpc(error=error))
    with pytest.raises(order_service.OrderServiceError) as caught:
        order_service.place_order(CheckoutDetails("Sam", "1 Example St"), [(1, 1)], "key-3")
    assert "permission" not in str(caught.value)  # NFR-SEC-20: no technical details


def test_stock_problem_reason_defaults_to_short():
    problem = StockProblem.from_json(
        {"product_id": 1, "name": "Mango Delight", "requested": 2, "available": 1}
    )
    assert problem.reason == "short"
