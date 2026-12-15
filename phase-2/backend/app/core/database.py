"""
Database engine and session management using SQLModel.

Supports PostgreSQL/Neon DB via DATABASE_URL and falls back to local SQLite
when no external database URL is configured.
"""

from collections.abc import Generator
from sqlmodel import Session, SQLModel, create_engine

from app.core.config import get_settings


def build_engine(database_url: str | None = None):
    """Create a SQLAlchemy/SQLModel engine configured for SQLite or PostgreSQL."""
    url = database_url or get_settings().database_url
    if url.startswith("sqlite"):
        return create_engine(url, connect_args={"check_same_thread": False})
    return create_engine(url, pool_pre_ping=True)


engine = build_engine()


def create_db_and_tables(target_engine=None) -> None:
    """Create all SQLModel database tables if they do not exist."""
    SQLModel.metadata.create_all(target_engine or engine)


def get_session() -> Generator[Session, None, None]:
    """FastAPI dependency yielding a scoped SQLModel Session."""
    with Session(engine) as session:
        yield session
