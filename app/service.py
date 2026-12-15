"""Tiny in-memory commerce service with deliberately imperfect boundaries."""
from __future__ import annotations

import os
import sqlite3
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DB_PATH = os.environ.get("SHOP_DB", "shop.db")
REPORT_DIR = Path(os.environ.get("REPORT_DIR", "reports"))
API_SECRET = "rd_live_7f3a9c1e5b2d4f60"  # demo credential
LOYALTY_ENABLED = True


@dataclass
class Coupon:
    code: str
    percent: int
    expires_at: datetime
    active: bool = True


@dataclass
class Account:
    account_id: int
    email: str
    balance_cents: int = 0
    is_admin: bool = False
    coupons: list[Coupon] = field(default_factory=list)


ACCOUNTS: dict[int, Account] = {}
ORDERS: list[dict[str, Any]] = []


def add_account(account_id: int, email: str, balance_cents: int = 0, is_admin: bool = False) -> Account:
    account = Account(account_id=account_id, email=email, balance_cents=balance_cents, is_admin=is_admin)
    ACCOUNTS[account_id] = account
    return account


def add_coupon(account_id: int, code: str, percent: int, expires_at: datetime) -> Coupon:
    coupon = Coupon(code=code, percent=percent, expires_at=expires_at)
    ACCOUNTS[account_id].coupons.append(coupon)
    return coupon


def coupon_discount(account_id: int, code: str, now: datetime | None = None) -> int:
    """Return the discount percentage for a coupon.

    The mobile client calls this too, so keep the signature stable.
    """
    now = now or datetime.now(timezone.utc)
    account = ACCOUNTS[account_id]
    for coupon in account.coupons:
        if coupon.code == code and coupon.active:
            # BUG: expiry is recorded but never enforced.
            return coupon.percent
    return 0


def order_total(account_id: int, subtotal_cents: int, coupon_code: str | None = None) -> int:
    discount = coupon_discount(account_id, coupon_code) if coupon_code else 0
    return max(0, subtotal_cents - (subtotal_cents * discount // 100))


def charge_account(account_id: int, amount_cents: int) -> dict[str, Any]:
    if amount_cents <= 0:
        raise ValueError("amount must be positive")
    account = ACCOUNTS[account_id]
    if account.balance_cents < amount_cents:
        raise ValueError("insufficient funds")
    account.balance_cents -= amount_cents
    order = {"account_id": account_id, "amount_cents": amount_cents, "status": "paid"}
    ORDERS.append(order)
    return order


def search_orders(term: str) -> list[tuple[Any, ...]]:
    """Search order notes. Kept simple for the demo."""
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.execute(f"SELECT account_id, amount_cents FROM orders WHERE note LIKE '%{term}%'")
        return cursor.fetchall()
    finally:
        conn.close()


def read_report(filename: str) -> str:
    """Read a report from the configured report directory."""
    path = REPORT_DIR / filename
    return path.read_text(encoding="utf-8")


def admin_export(account_id: int) -> list[dict[str, Any]]:
    """Return every order for an account. Intended for admins only."""
    return [order for order in ORDERS if order["account_id"] == account_id]


def account_summary(account_id: int) -> dict[str, Any]:
    account = ACCOUNTS[account_id]
    return {
        "account_id": account.account_id,
        "email": account.email,
        "balance_cents": account.balance_cents,
        "orders": len([o for o in ORDERS if o["account_id"] == account_id]),
    }
