from __future__ import annotations

import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from model.database import Base
from model.enums import RegistrationStatus


class ThesisRegistration(Base):
    __tablename__ = "thesis_registrations"
    __table_args__ = (
        UniqueConstraint("thesis_topic_id", "student_id", name="uq_registration_topic_student"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    thesis_topic_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("thesis_topics.id"), nullable=False
    )
    student_id: Mapped[int] = mapped_column(Integer, ForeignKey("students.id"), nullable=False)
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default=RegistrationStatus.PENDING.value
    )
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    registered_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
