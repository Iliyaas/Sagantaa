import hashlib
import hmac
import json
from urllib.parse import urlencode

import pytest

from app.security.telegram import TelegramAuthError, verify_telegram_init_data


BOT_TOKEN = "staging-test-token-do-not-use-in-production"


def signed_init_data(auth_date: int) -> str:
    fields = {
        "auth_date": str(auth_date),
        "query_id": "AAE-test-query",
        "user": json.dumps(
            {"id": 123456789, "first_name": "Test", "username": "staging_user"},
            separators=(",", ":"),
        ),
    }
    check_string = "\n".join(f"{k}={v}" for k, v in sorted(fields.items()))
    secret = hmac.new(BOT_TOKEN.encode(), b"WebAppData", hashlib.sha256).digest()
    signature = hmac.new(secret, check_string.encode(), hashlib.sha256).hexdigest()
    return urlencode({**fields, "hash": signature})


def test_accepts_valid_signed_init_data():
    payload = verify_telegram_init_data(
        signed_init_data(1_700_000_000), BOT_TOKEN, now=1_700_000_100
    )
    assert payload["telegram_id"] == 123456789
    assert payload["username"] == "staging_user"


def test_rejects_tampered_user_data():
    data = signed_init_data(1_700_000_000).replace("staging_user", "attacker")
    with pytest.raises(TelegramAuthError):
        verify_telegram_init_data(data, BOT_TOKEN, now=1_700_000_100)


def test_rejects_expired_init_data():
    with pytest.raises(TelegramAuthError, match="expired"):
        verify_telegram_init_data(
            signed_init_data(1_700_000_000),
            BOT_TOKEN,
            max_age_seconds=60,
            now=1_700_000_100,
        )


def test_rejects_missing_bot_token():
    with pytest.raises(TelegramAuthError):
        verify_telegram_init_data(signed_init_data(1_700_000_000), "", now=1_700_000_100)
