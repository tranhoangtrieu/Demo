from __future__ import annotations

import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from model.database import Base
from model.enums import ThesisTopicStatus


class ThesisTopic(Base):
    __tablename__ = "thesis_topics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    research_field: Mapped[str | None] = mapped_column(String(200), nullable=True)
    academic_year: Mapped[str] = mapped_column(String(20), nullable=False)
    semester: Mapped[str | None] = mapped_column(String(50), nullable=True)
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default=ThesisTopicStatus.DRAFT.value
    )
    max_slots: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    supervisor_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("supervisors.id"), nullable=False
    )
    major_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("majors.id"), nullable=True)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
