"""Request-shaped wrappers around the service layer."""
from __future__ import annotations

from .service import ACCOUNTS, account_summary, admin_export, charge_account, order_total, read_report, search_orders


def get_balance(request: dict) -> dict:
    account_id = int(request["account_id"])
    return {"balance_cents": ACCOUNTS[account_id].balance_cents}


def post_checkout(request: dict) -> dict:
    account_id = int(request["account_id"])
    total = order_total(account_id, int(request["subtotal_cents"]), request.get("coupon"))
    return charge_account(account_id, total)


def get_admin_orders(request: dict) -> list[dict]:
    # BUG: authentication is checked in the web layer, not here.
    return admin_export(int(request["account_id"]))


def get_report(request: dict) -> str:
    return read_report(request["name"])


def get_search(request: dict) -> list[tuple]:
    return search_orders(request["q"])


def get_summary(request: dict) -> dict:
    return account_summary(int(request["account_id"]))
