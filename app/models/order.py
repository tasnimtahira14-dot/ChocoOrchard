"""Data shapes for checkout and orders (US-14 to US-19).

`place_order()` in the database returns JSON. These dataclasses turn it into
typed Python objects, so views never dig through dictionaries.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Any, Literal

# Field limits — the same numbers as the checks in place_order() and the orders table.
NAME_MIN, NAME_MAX = 2, 80
ADDRESS_MIN, ADDRESS_MAX = 5, 300
INSTRUCTIONS_MAX = 500


@dataclass(frozen=True)
class CheckoutDetails:
    """What the shopper types into the checkout form. No payment fields (US-15)."""

    customer_name: str
    delivery_address: str
    special_instructions: str = ""

    def cleaned(self) -> CheckoutDetails:
        return CheckoutDetails(
            customer_name=self.customer_name.strip(),
            delivery_address=self.delivery_address.strip(),
            special_instructions=self.special_instructions.strip(),
        )


def validate_checkout(details: CheckoutDetails) -> dict[str, str]:
    """Return {field name: error message}. An empty dict means the form is fine.

    The database checks the same rules again; this gives friendly inline errors first.
    """
    d = details.cleaned()
    errors: dict[str, str] = {}
    if not d.customer_name:
        errors["customer_name"] = "Please enter your name."
    elif not NAME_MIN <= len(d.customer_name) <= NAME_MAX:
        errors["customer_name"] = f"Your name should be {NAME_MIN} to {NAME_MAX} characters."
    if not d.delivery_address:
        errors["delivery_address"] = "Please enter a delivery address."
    elif not ADDRESS_MIN <= len(d.delivery_address) <= ADDRESS_MAX:
        errors["delivery_address"] = (
            f"The address should be {ADDRESS_MIN} to {ADDRESS_MAX} characters."
        )
    if len(d.special_instructions) > INSTRUCTIONS_MAX:
        errors["special_instructions"] = (
            f"Special instructions can be at most {INSTRUCTIONS_MAX} characters."
        )
    return errors


@dataclass(frozen=True)
class OrderItem:
    product_id: int
    product_name: str
    unit_price: Decimal
    quantity: int
    line_total: Decimal

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> OrderItem:
        return cls(
            product_id=int(data["product_id"]),
            product_name=data["product_name"],
            unit_price=Decimal(str(data["unit_price"])),
            quantity=int(data["quantity"]),
            line_total=Decimal(str(data["line_total"])),
        )


@dataclass(frozen=True)
class OrderConfirmation:
    """Everything the confirmation page shows (US-19 AC1)."""

    id: int
    order_number: str
    created_at: datetime
    status: str
    customer_name: str
    delivery_address: str
    special_instructions: str | None
    total: Decimal
    items: tuple[OrderItem, ...]

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> OrderConfirmation:
        return cls(
            id=int(data["id"]),
            order_number=data["order_number"],
            created_at=datetime.fromisoformat(data["created_at"]),
            status=data["status"],
            customer_name=data["customer_name"],
            delivery_address=data["delivery_address"],
            special_instructions=data.get("special_instructions"),
            total=Decimal(str(data["total"])),
            items=tuple(OrderItem.from_json(item) for item in data.get("items") or ()),
        )


@dataclass(frozen=True)
class StockProblem:
    """A cart line the database could not fill (US-16 AC1)."""

    product_id: int
    name: str | None  # None when the product no longer exists
    requested: int
    available: int
    reason: Literal["short", "unavailable"]

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> StockProblem:
        return cls(
            product_id=int(data["product_id"]),
            name=data.get("name"),
            requested=int(data["requested"]),
            available=int(data["available"]),
            reason="unavailable" if data.get("reason") == "unavailable" else "short",
        )

    def message(self, fallback_name: str) -> str:
        """e.g. 'Mango Delight: only 1 left.' (doc 02 S6)."""
        name = self.name or fallback_name
        if self.reason == "unavailable":
            return f"{name}: no longer available."
        if self.available == 0:
            return f"{name}: out of stock."
        return f"{name}: only {self.available} left."


@dataclass(frozen=True)
class PlaceOrderResult:
    """Either an order (placed) or the stock problems that stopped it."""

    order: OrderConfirmation | None = None
    problems: tuple[StockProblem, ...] = ()
    already_placed: bool = False

    @property
    def placed(self) -> bool:
        return self.order is not None

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> PlaceOrderResult:
        if data.get("status") == "placed":
            return cls(
                order=OrderConfirmation.from_json(data["order"]),
                already_placed=bool(data.get("already_placed")),
            )
        if data.get("status") == "stock_problem":
            return cls(problems=tuple(StockProblem.from_json(p) for p in data["problems"]))
        raise ValueError(f"Unexpected place_order status: {data.get('status')!r}")
