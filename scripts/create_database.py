"""
Tạo database PostgreSQL nếu chưa tồn tại, dựa trên DATABASE_URL.

Ví dụ:
  set DATABASE_URL=postgresql+psycopg2://postgres:123456@localhost:5432/dotnet_template_db
  python scripts/create_database.py

Lưu ý:
- Script chỉ tạo database (CREATE DATABASE), chưa tạo bảng.
- Sau đó chạy: python scripts/init_db.py để tạo bảng.
"""

from __future__ import annotations

import os
from urllib.parse import urlparse

import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT


def _parse_database_url(url: str) -> dict[str, str | int]:
    # Accept both:
    # - postgresql+psycopg2://user:pass@host:5432/db
    # - postgresql://user:pass@host:5432/db
    cleaned = url.replace("postgresql+psycopg2://", "postgresql://", 1)
    u = urlparse(cleaned)

    if u.scheme != "postgresql":
        raise ValueError("DATABASE_URL must be a postgresql URL")

    if not u.hostname:
        raise ValueError("DATABASE_URL missing hostname")

    dbname = (u.path or "").lstrip("/")
    if not dbname:
        raise ValueError("DATABASE_URL missing database name in path")

    return {
        "host": u.hostname,
        "port": int(u.port or 5432),
        "user": u.username or "postgres",
        "password": u.password or "",
        "dbname": dbname,
    }


def create_database_if_missing(database_url: str) -> None:
    info = _parse_database_url(database_url)
    dbname = info["dbname"]

    # Connect to default maintenance DB to create target DB.
    conn = psycopg2.connect(
        host=info["host"],
        port=info["port"],
        user=info["user"],
        password=info["password"],
        dbname="postgres",
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (dbname,))
            exists = cur.fetchone() is not None
            if exists:
                print(f"Database already exists: {dbname}")
                return

            cur.execute(f'CREATE DATABASE "{dbname}"')
            print(f"Database created: {dbname}")
    finally:
        conn.close()


def main() -> None:
    database_url = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg2://postgres:123456@localhost:5432/dotnet_template_db",
    )
    create_database_if_missing(database_url)


if __name__ == "__main__":
    main()

