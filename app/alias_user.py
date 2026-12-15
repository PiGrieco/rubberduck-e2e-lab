"""Callers that hide the coupon_discount name from a plain grep."""
from __future__ import annotations

from . import service
from .service import coupon_discount as cd


def quote_total(account_id: int, subtotal_cents: int, code: str) -> int:
    """Aliased import: grep for coupon_discount will not find this call."""
    discount = cd(account_id, code)
    return subtotal_cents - (subtotal_cents * discount // 100)


def dynamic_discount(account_id: int, code: str) -> int:
    """Dynamic dispatch through getattr."""
    return getattr(service, "coupon_discount")(account_id, code)
