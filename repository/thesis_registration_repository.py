from __future__ import annotations

from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from model.enums import RegistrationStatus
from model.thesis_registration import ThesisRegistration


class ThesisRegistrationRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, fields: dict[str, Any]) -> ThesisRegistration:
        reg = ThesisRegistration(**fields)
        self.db.add(reg)
        self.db.commit()
        self.db.refresh(reg)
        return reg

    def get_by_id(self, registration_id: int) -> ThesisRegistration | None:
        return self.db.get(ThesisRegistration, registration_id)

    def list(
        self,
        *,
        skip: int = 0,
        limit: int = 100,
        thesis_topic_id: int | None = None,
        student_id: int | None = None,
        status: str | None = None,
    ) -> list[ThesisRegistration]:
        stmt = select(ThesisRegistration)
        if thesis_topic_id is not None:
            stmt = stmt.where(ThesisRegistration.thesis_topic_id == thesis_topic_id)
        if student_id is not None:
            stmt = stmt.where(ThesisRegistration.student_id == student_id)
        if status is not None:
            stmt = stmt.where(ThesisRegistration.status == status)
        stmt = stmt.order_by(ThesisRegistration.id.desc()).offset(skip).limit(limit)
        return list(self.db.execute(stmt).scalars().all())

    def update(self, registration_id: int, fields: dict[str, Any]) -> ThesisRegistration | None:
        row = self.get_by_id(registration_id)
        if row is None:
            return None
        allowed = {"thesis_topic_id", "student_id", "status", "note"}
        for key, value in fields.items():
            if key not in allowed:
                continue
            setattr(row, key, value.value if hasattr(value, "value") else value)
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def delete(self, registration_id: int) -> bool:
        row = self.get_by_id(registration_id)
        if row is None:
            return False
        self.db.delete(row)
        self.db.commit()
        return True

    def count_approved_for_topic(self, thesis_topic_id: int) -> int:
        return int(
            self.db.execute(
                select(func.count())
                .select_from(ThesisRegistration)
                .where(
                    ThesisRegistration.thesis_topic_id == thesis_topic_id,
                    ThesisRegistration.status == RegistrationStatus.APPROVED.value,
                )
            ).scalar_one()
        )

    def exists_pair(self, thesis_topic_id: int, student_id: int, exclude_id: int | None = None) -> bool:
        stmt = (
            select(func.count())
            .select_from(ThesisRegistration)
            .where(
                ThesisRegistration.thesis_topic_id == thesis_topic_id,
                ThesisRegistration.student_id == student_id,
            )
        )
        if exclude_id is not None:
            stmt = stmt.where(ThesisRegistration.id != exclude_id)
        return int(self.db.execute(stmt).scalar_one()) > 0
