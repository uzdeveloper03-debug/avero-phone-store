import hashlib
import hmac
import time
from decimal import Decimal

import httpx
from fastapi import HTTPException

from app.core.config import get_settings

TOLOVGO_API = "https://pay.tolovgo.uz/api"


def amount_to_uzs(amount: Decimal) -> int:
    if amount != amount.to_integral_value():
        raise ValueError("TolovGo accepts whole UZS amounts only")
    value = int(amount)
    if not 1_000 <= value <= 99_999_999:
        raise ValueError("TolovGo payment amount must be between 1,000 and 99,999,999 UZS")
    return value


def verify_tolovgo_signature(query_string: str, timestamp: str, signature: str, secret: str,
                             now: int | None = None, tolerance_seconds: int = 300) -> bool:
    if not timestamp or not signature or not secret:
        return False
    try:
        ts = int(timestamp)
    except ValueError:
        return False
    current = int(time.time()) if now is None else now
    if abs(current - ts) > tolerance_seconds:
        return False
    supplied = signature.removeprefix("sha256=")
    expected = hmac.new(secret.encode(), f"{timestamp}.{query_string}".encode(),
                        hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, supplied)


def create_checkout(amount: int, order_id: int) -> dict:
    settings = get_settings()
    if not settings.tolovgo_api_key:
        raise HTTPException(503, "TolovGo API key is missing; configure the test key in Railway")
    if settings.tolovgo_mode not in {"test", "live"}:
        raise HTTPException(503, "TOLOVGO_MODE must be test or live")
    if settings.tolovgo_mode == "test" and not settings.tolovgo_api_key.startswith("test_"):
        raise HTTPException(503, "Test mode requires a TolovGo test key beginning with test_")
    if settings.tolovgo_mode == "live" and settings.tolovgo_api_key.startswith("test_"):
        raise HTTPException(503, "Live mode requires a production TolovGo API key")
    if not settings.public_api_url:
        raise HTTPException(503, "Public API URL is not configured")
    if not settings.tolovgo_webhook_secret:
        raise HTTPException(503, "TolovGo webhook secret is missing; configure it in Railway")
    try:
        response = httpx.post(
            f"{TOLOVGO_API}/create",
            headers={"X-Api-Key": settings.tolovgo_api_key},
            data={
                "amount": amount,
                "note": f"AVERO order #{order_id}",
                "callback_url": settings.public_api_url.rstrip("/") + "/api/payments/tolovgo/callback",
            },
            timeout=20,
        )
        response.raise_for_status()
        data = response.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise HTTPException(502, "TolovGo payment creation failed") from exc
    if not data.get("ok") or not data.get("order_id") or not data.get("pay_url"):
        raise HTTPException(502, "TolovGo returned an invalid payment response")
    return data


def fetch_tolovgo_status(provider_order_id: str) -> dict:
    settings = get_settings()
    try:
        response = httpx.get(
            f"{TOLOVGO_API}/status/{provider_order_id}",
            headers={"X-Api-Key": settings.tolovgo_api_key},
            timeout=15,
        )
        response.raise_for_status()
        return response.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise HTTPException(502, "Could not verify payment with TolovGo") from exc


def verify_tolovgo_event(event: str, status: str) -> bool:
    """Ensure the signed event name matches the status in the callback query."""
    return bool(event) and event == f"order.{status}"
