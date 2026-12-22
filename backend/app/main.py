from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.config import get_settings
from app.database import database_is_ready
from app.security.telegram import TelegramAuthError, verify_telegram_init_data

settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Independent staging API foundation. Production migration is not enabled.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


class TelegramInitDataRequest(BaseModel):
    init_data: str = Field(min_length=1, max_length=16_384)


@app.get("/")
def root():
    return {"ok": True, "service": settings.app_name, "environment": settings.app_env}


@app.get("/health/live")
def live():
    return {"ok": True, "status": "alive"}


@app.get("/health/ready")
def ready():
    try:
        db_ready = database_is_ready()
    except Exception:
        db_ready = False
    if not db_ready:
        raise HTTPException(status_code=503, detail="Database is not configured or unavailable.")
    return {"ok": True, "status": "ready", "database": "connected"}


@app.post(f"{settings.api_prefix}/auth/telegram")
def authenticate_telegram(payload: TelegramInitDataRequest):
    if not settings.telegram_bot_token:
        raise HTTPException(status_code=503, detail="Telegram authentication is not configured.")
    try:
        identity = verify_telegram_init_data(
            payload.init_data,
            settings.telegram_bot_token,
            settings.telegram_init_data_max_age_seconds,
        )
    except TelegramAuthError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc

    # This endpoint verifies identity only. It does not create a user, school,
    # session, membership, or any database record.
    return {
        "ok": True,
        "result": {
            "ok": True,
            "authenticated": True,
            "identity": identity,
        },
    }
