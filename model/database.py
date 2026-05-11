import os
from pathlib import Path
from typing import Generator

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
# override=True: .env wins over stale DATABASE_URL in shell/IDE (common cause of empty lists).
load_dotenv(_PROJECT_ROOT / ".env", override=True)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://postgres:123456@localhost:5432/dotnet_template_db",
)


def _require_postgres_url(url: str) -> None:
    u = url.strip().lower()
    if u.startswith("postgresql") or u.startswith("postgres://"):
        return
    raise RuntimeError(
        "Only PostgreSQL is supported. Set DATABASE_URL to a postgresql URL, e.g. "
        "postgresql+psycopg2://user:password@localhost:5432/your_db"
    )


_require_postgres_url(DATABASE_URL)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
