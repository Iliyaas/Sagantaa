"""Database engine setup. No schema or migration runs automatically."""
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from app.config import get_settings


def build_engine() -> Engine | None:
    url = get_settings().database_url.strip()
    if not url:
        return None
    # Normalize common provider URL schemes to the psycopg 3 SQLAlchemy dialect.
    if url.startswith("postgres://"):
        url = "postgresql+psycopg://" + url[len("postgres://"):]
    elif url.startswith("postgresql://") and "+psycopg" not in url:
        url = "postgresql+psycopg://" + url[len("postgresql://"):]
    return create_engine(url, pool_pre_ping=True, pool_recycle=300)


engine = build_engine()


def database_is_ready() -> bool:
    if engine is None:
        return False
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return True
