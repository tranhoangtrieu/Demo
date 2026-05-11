from __future__ import annotations

import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from model.database import Base


class ThesisAttachment(Base):
    __tablename__ = "thesis_attachments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    thesis_registration_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("thesis_registrations.id"), nullable=False
    )

    # Original file info from user upload
    original_filename: Mapped[str] = mapped_column(String(500), nullable=False)
    content_type: Mapped[str | None] = mapped_column(String(200), nullable=True)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Storage info on disk
    storage_path: Mapped[str] = mapped_column(String(800), nullable=False)

    # Logical type to help UI filtering
    file_kind: Mapped[str] = mapped_column(String(20), nullable=False)  # pdf|image|video|other

    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    uploaded_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

