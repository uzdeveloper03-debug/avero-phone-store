import hashlib
import hmac
import json
import time
from urllib.parse import parse_qsl

from fastapi import Header, HTTPException

from app.core.config import get_settings


def validate_telegram_init_data(init_data: str, max_age_seconds: int = 86400) -> dict:
    settings = get_settings()
    if not settings.bot_token:
        raise HTTPException(503, "Telegram authentication is not configured")
    values = dict(parse_qsl(init_data, keep_blank_values=True))
    received_hash = values.pop("hash", "")
    if not received_hash:
        raise HTTPException(401, "Missing Telegram signature")
    data_check_string = "\n".join(f"{key}={value}" for key, value in sorted(values.items()))
    secret_key = hmac.new(b"WebAppData", settings.bot_token.encode(), hashlib.sha256).digest()
    expected_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected_hash, received_hash):
        raise HTTPException(401, "Invalid Telegram signature")
    try:
        auth_date = int(values["auth_date"])
        user = json.loads(values["user"])
    except (KeyError, ValueError, TypeError) as exc:
        raise HTTPException(401, "Invalid Telegram user data") from exc
    now = int(time.time())
    if auth_date > now + 30 or now - auth_date > max_age_seconds:
        raise HTTPException(401, "Telegram login data expired")
    return user


def require_telegram_user(x_telegram_init_data: str = Header(default="")) -> dict:
    if get_settings().app_env != "production":
        return {"id": 0, "is_dev": True}
    if not x_telegram_init_data:
        raise HTTPException(401, "Open AVERO inside Telegram to continue")
    return validate_telegram_init_data(x_telegram_init_data)


def require_admin(
    x_telegram_init_data: str = Header(default=""),
    x_admin_api_token: str = Header(default=""),
    x_bot_api_token: str = Header(default=""),
) -> dict:
    settings = get_settings()
    if settings.app_env != "production":
        return {"id": 0, "is_dev": True}
    # Server-to-server bot authentication uses the existing Telegram bot token.
    # This avoids fragile cross-service secret references in Railway.
    if settings.bot_token and hmac.compare_digest(x_bot_api_token, settings.bot_token):
        return {"id": -1, "via": "bot"}
    if settings.admin_api_token and hmac.compare_digest(x_admin_api_token, settings.admin_api_token):
        return {"id": -1, "via": "bot"}
    user = validate_telegram_init_data(x_telegram_init_data)
    if int(user.get("id", 0)) not in settings.admin_ids:
        raise HTTPException(403, "Administrator access required")
    return user
