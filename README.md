# RubberDuck E2E Lab

A small Python service used to exercise RubberDuck's code intelligence, security analysis, MCP tools, and pull-request review.

## Layout

- `app/service.py` — accounts, coupons, orders, admin export, reporting.
- `app/api.py` — thin request handlers.
- `tests/test_service.py` — pytest coverage.

## Run

```bash
python -m pytest -q
```
