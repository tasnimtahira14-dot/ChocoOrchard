"""Data shapes for the catalog (US-01, US-02).

Rows arrive from Supabase as plain dictionaries. Turning them into small
dataclasses gives pages clear field names and type hints, and keeps database
column names in one place.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Any, Literal

# Same threshold as the owner's low-stock alert (US-31) and doc 02 §4.2:
# "Only N left" is shown only when stock is 10 or less.
LOW_STOCK_THRESHOLD = 10

Availability = Literal["in_stock", "low_stock", "out_of_stock"]


@dataclass(frozen=True)
class CategorySummary:
    """A category tile: name, image and how many products it has."""

    id: int
    slug: str
    name: str
    sort_order: int
    product_count: int
    image_path: str | None = None
    image_alt: str | None = None

    @classmethod
    def from_row(cls, row: dict[str, Any]) -> CategorySummary:
        return cls(
            id=int(row["id"]),
            slug=row["slug"],
            name=row["name"],
            sort_order=int(row["sort_order"]),
            product_count=int(row["product_count"]),
            image_path=row.get("image_path"),
            image_alt=row.get("image_alt"),
        )


@dataclass(frozen=True)
class Product:
    """One chocolate as shown on a product card."""

    id: int
    sku: str
    name: str
    flavor: str
    category_slug: str
    category_name: str
    short_description: str
    price: Decimal
    stock_quantity: int
    image_path: str
    image_alt: str
    allergens: tuple[str, ...]
    is_staff_pick: bool

    @classmethod
    def from_row(cls, row: dict[str, Any]) -> Product:
        # The category comes from an embedded select: {"categories": {"slug": ..., "name": ...}}
        category = row.get("categories") or {}
        return cls(
            id=int(row["id"]),
            sku=row["sku"],
            name=row["name"],
            flavor=row["flavor"],
            category_slug=category.get("slug", ""),
            category_name=category.get("name", ""),
            short_description=row["short_description"],
            # str() first: Decimal(6.99) from a float would give 6.9900000000000002131...
            price=Decimal(str(row["price"])),
            stock_quantity=int(row["stock_quantity"]),
            image_path=row["image_path"],
            image_alt=row["image_alt"],
            allergens=tuple(row.get("allergens") or ()),
            is_staff_pick=bool(row.get("is_staff_pick", False)),
        )

    @property
    def availability(self) -> Availability:
        """Stock state from REAL data only — never invented scarcity (doc 02 §4.2)."""
        if self.stock_quantity <= 0:
            return "out_of_stock"
        if self.stock_quantity <= LOW_STOCK_THRESHOLD:
            return "low_stock"
        return "in_stock"

    @property
    def can_add_to_cart(self) -> bool:
        return self.stock_quantity > 0
