"""Loyalty and refund features."""
from __future__ import annotations

from .service import ACCOUNTS, ORDERS, charge_account, coupon_discount


def loyalty_percent(account_id: int) -> int:
    """Return the loyalty discount for an account."""
    account = ACCOUNTS[account_id]
    return 10 if account.balance_cents >= 10_000 else 5


def discounted_total(account_id: int, subtotal_cents: int, coupon_code: str | None = None) -> int:
    """Apply loyalty and an optional coupon, capped at 40%."""
    percent = loyalty_percent(account_id)
    if coupon_code:
        percent += coupon_discount(account_id, coupon_code)
    percent = min(percent, 40)
    return max(0, subtotal_cents - (subtotal_cents * percent // 100))


def bulk_refund(account_id: int, order_indexes: list[int]) -> int:
    """Refund selected orders and restore the balance."""
    refunded = 0
    for index in order_indexes:
        order = ORDERS[index]
        if order["account_id"] != account_id:
            continue
        # BUG: charge_account rejects non-positive amounts.
        charge_account(account_id, -order["amount_cents"])
        refunded += order["amount_cents"]
    return refunded
