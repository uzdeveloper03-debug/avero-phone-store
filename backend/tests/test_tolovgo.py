import hashlib
import hmac

import pytest

from app.payments import amount_to_uzs, verify_tolovgo_event, verify_tolovgo_signature


def test_amount_to_uzs_accepts_whole_sums():
    from decimal import Decimal
    assert amount_to_uzs(Decimal("1500000.00")) == 1500000


@pytest.mark.parametrize("amount", ["999", "100000000", "1000.50"])
def test_amount_to_uzs_rejects_invalid_amounts(amount):
    from decimal import Decimal
    with pytest.raises(ValueError):
        amount_to_uzs(Decimal(amount))


def test_tolovgo_signature_accepts_valid_signature():
    timestamp = "1793207232"
    query = "status=paid&order_id=1042&amount=25000&note=Order"
    secret = "test-webhook-secret"
    digest = hmac.new(secret.encode(), f"{timestamp}.{query}".encode(), hashlib.sha256).hexdigest()
    assert verify_tolovgo_signature(query, timestamp, f"sha256={digest}", secret,
                                    now=int(timestamp))


def test_tolovgo_signature_rejects_tampering_and_replay():
    timestamp = "1793207232"
    query = "status=paid&order_id=1042&amount=25000"
    secret = "test-webhook-secret"
    digest = hmac.new(secret.encode(), f"{timestamp}.{query}".encode(), hashlib.sha256).hexdigest()
    assert not verify_tolovgo_signature(query + "&amount=1", timestamp, digest, secret,
                                        now=int(timestamp))
    assert not verify_tolovgo_signature(query, timestamp, digest, secret,
                                        now=int(timestamp) + 301)


@pytest.mark.parametrize(("event", "status", "expected"), [
    ("order.paid", "paid", True),
    ("order.expired", "expired", True),
    ("order.cancelled", "cancelled", True),
    ("order.paid", "cancelled", False),
    ("", "paid", False),
])
def test_tolovgo_event_matches_callback_status(event, status, expected):
    assert verify_tolovgo_event(event, status) is expected
