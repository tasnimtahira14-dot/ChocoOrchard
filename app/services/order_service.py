"""Place orders through the database function place_order() (US-16 to US-18).

The app never inserts orders or changes stock itself. It sends the cart to
place_order(), which re-checks stock, uses current prices, saves the order and
deducts stock in ONE transaction. See
supabase/migrations/20261203000200_orders_place_order.sql.
"""

from __future__ import annotations

import logging
from collections.abc import Iterable

from postgrest.exceptions import APIError

from app.models.order import CheckoutDetails, PlaceOrderResult
from app.services.supabase_client import get_public_client

logger = logging.getLogger(__name__)

INVALID_INPUT_SQLSTATE = "22023"  # raised by place_order() for bad form or cart input


class CheckoutInputError(ValueError):
    """The database rejected the input. The message is written for shoppers."""


class OrderServiceError(RuntimeError):
    """The order could not be placed for a technical reason. Safe to retry."""


def place_order(
    details: CheckoutDetails,
    lines: Iterable[tuple[int, int]],
    idempotency_key: str,
) -> PlaceOrderResult:
    """Send the order to the database.

    `lines` are (product_id, quantity) pairs. `idempotency_key` must stay the same
    for retries of one checkout, so a double click creates only one order (US-17 AC3).
    """
    d = details.cleaned()
    payload = {
        "p_customer_name": d.customer_name,
        "p_delivery_address": d.delivery_address,
        "p_special_instructions": d.special_instructions or None,
        "p_items": [{"product_id": pid, "quantity": qty} for pid, qty in lines],
        "p_idempotency_key": idempotency_key,
    }
    # Until sign-in exists this is the shared, sessionless client (guest checkout).
    # When US-14/US-22 arrive, use the signed-in user's own client here instead.
    client = get_public_client()
    try:
        response = client.rpc("place_order", payload).execute()
    except APIError as error:
        if error.code == INVALID_INPUT_SQLSTATE:
            # Our own friendly message from the function, e.g. "Your cart is empty."
            raise CheckoutInputError(error.message or "Please check your details.") from error
        logger.exception("place_order failed (code=%s)", error.code)
        raise OrderServiceError("Something went wrong on our side.") from error
    except Exception as error:  # noqa: BLE001 - network errors etc. become one friendly error
        logger.exception("place_order failed")
        raise OrderServiceError("Something went wrong on our side.") from error

    try:
        return PlaceOrderResult.from_json(response.data)
    except (KeyError, TypeError, ValueError) as error:
        logger.exception("place_order returned an unexpected result")
        raise OrderServiceError("Something went wrong on our side.") from error
