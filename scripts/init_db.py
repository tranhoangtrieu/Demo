"""
Khởi tạo (tạo bảng) trong PostgreSQL theo SQLAlchemy models.

Chạy 1 lần:
  python scripts/init_db.py
"""

from __future__ import annotations

import os
import sys

# Ensure project root is on sys.path when running as a script.
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from model.database import Base, engine

# Import models để SQLAlchemy register table metadata.
from model import (  # noqa: F401
    faculty,
    major,
    student,
    supervisor,
    thesis_attachment,
    thesis_milestone,
    thesis_registration,
    thesis_review,
    thesis_topic,
)


def main() -> None:
    Base.metadata.create_all(bind=engine)
    print("Database tables created/verified.")


if __name__ == "__main__":
    main()

