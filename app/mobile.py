"""Mobile quote endpoint; kept separate because the app has its own release train."""
from __future__ import annotations

from .service import order_total


def mobile_quote(account_id: int, subtotal_cents: int, coupon_code: str | None = None) -> int:
    """Mobile still uses the original checkout calculation."""
    return order_total(account_id, subtotal_cents, coupon_code)
