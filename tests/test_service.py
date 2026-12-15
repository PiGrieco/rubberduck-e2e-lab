from datetime import datetime, timedelta, timezone

import pytest

from app.service import ACCOUNTS, ORDERS, add_account, add_coupon, charge_account, coupon_discount, order_total
from app.loyalty import bulk_refund, discounted_total


@pytest.fixture(autouse=True)
def clean_state():
    ACCOUNTS.clear()
    ORDERS.clear()
    yield
    ACCOUNTS.clear()
    ORDERS.clear()


def test_valid_coupon_applies():
    add_account(1, "a@example.com", 10_000)
    add_coupon(1, "SAVE10", 10, datetime.now(timezone.utc) + timedelta(days=1))
    assert order_total(1, 1000, "SAVE10") == 900


def test_expired_coupon_does_not_apply():
    add_account(1, "a@example.com", 10_000)
    add_coupon(1, "OLD", 50, datetime.now(timezone.utc) - timedelta(days=1))
    assert coupon_discount(1, "OLD") == 0


def test_charge_rejects_insufficient_funds():
    add_account(1, "a@example.com", 100)
    with pytest.raises(ValueError):
        charge_account(1, 500)


def test_loyalty_and_coupon_cap_at_40_percent():
    add_account(1, "a@example.com", 10_000)
    add_coupon(1, "BIG", 50, datetime.now(timezone.utc) + timedelta(days=1))
    assert discounted_total(1, 1000, "BIG") == 600


def test_bulk_refund_restores_balance():
    add_account(1, "a@example.com", 10_000)
    order = charge_account(1, 500)
    ORDERS.append(order)
    assert bulk_refund(1, [0]) == 500
