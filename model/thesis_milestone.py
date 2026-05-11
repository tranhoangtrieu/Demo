from __future__ import annotations

import datetime

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from model.database import Base


class ThesisMilestone(Base):
    __tablename__ = "thesis_milestones"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    thesis_registration_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("thesis_registrations.id"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    due_date: Mapped[datetime.date | None] = mapped_column(Date, nullable=True)
    completed_at: Mapped[datetime.datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
