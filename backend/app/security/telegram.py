"""Telegram Mini App initData signature verification.

Never accept a Telegram user ID supplied separately by the browser.
The identity returned here is derived only from verified initData.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import time
from urllib.parse import parse_qsl


class TelegramAuthError(ValueError):
    """Raised when Telegram initData is missing, invalid, or expired."""


def verify_telegram_init_data(
    init_data: str,
    bot_token: str,
    max_age_seconds: int = 86_400,
    now: int | None = None,
) -> dict:
    if not init_data or not bot_token:
        raise TelegramAuthError("Telegram authentication is not configured.")

    try:
        pairs = parse_qsl(init_data, keep_blank_values=True, strict_parsing=True)
        values = dict(pairs)
    except ValueError as exc:
        raise TelegramAuthError("Malformed Telegram initData.") from exc

    # Duplicate keys make signature interpretation ambiguous; reject them.
    if len(values) != len(pairs):
        raise TelegramAuthError("Malformed Telegram initData.")

    received_hash = values.pop("hash", None)
    if not received_hash or len(received_hash) != 64:
        raise TelegramAuthError("Missing Telegram signature.")

    data_check_string = "\n".join(
        f"{key}={value}" for key, value in sorted(values.items())
    )
    # Telegram Web Apps: secret_key = HMAC_SHA256(bot_token, "WebAppData")
    secret_key = hmac.new(
        bot_token.encode("utf-8"), b"WebAppData", hashlib.sha256
    ).digest()
    expected_hash = hmac.new(
        secret_key, data_check_string.encode("utf-8"), hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(expected_hash, received_hash):
        raise TelegramAuthError("Invalid Telegram signature.")

    try:
        auth_date = int(values["auth_date"])
    except (KeyError, TypeError, ValueError) as exc:
        raise TelegramAuthError("Missing or invalid Telegram auth date.") from exc

    current_time = int(time.time()) if now is None else int(now)
    age = current_time - auth_date
    if age < -30 or age > max_age_seconds:
        raise TelegramAuthError("Telegram login data has expired.")

    try:
        user = json.loads(values["user"])
    except (KeyError, TypeError, json.JSONDecodeError) as exc:
        raise TelegramAuthError("Telegram user profile is missing or invalid.") from exc

    if not isinstance(user, dict) or not isinstance(user.get("id"), int):
        raise TelegramAuthError("Verified Telegram user ID is missing.")

    return {
        "telegram_id": user["id"],
        "first_name": user.get("first_name", ""),
        "last_name": user.get("last_name", ""),
        "username": user.get("username"),
        "language_code": user.get("language_code"),
        "auth_date": auth_date,
    }
