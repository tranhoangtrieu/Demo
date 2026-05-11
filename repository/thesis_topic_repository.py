from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from model.thesis_topic import ThesisTopic


class ThesisTopicRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, fields: dict[str, Any]) -> ThesisTopic:
        row = ThesisTopic(**fields)
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def get_by_id(self, topic_id: int) -> ThesisTopic | None:
        return self.db.get(ThesisTopic, topic_id)

    def list(
        self,
        *,
        skip: int = 0,
        limit: int = 100,
        academic_year: str | None = None,
        status: str | None = None,
        supervisor_id: int | None = None,
        major_id: int | None = None,
    ) -> list[ThesisTopic]:
        stmt = select(ThesisTopic)
        if academic_year is not None:
            stmt = stmt.where(ThesisTopic.academic_year == academic_year)
        if status is not None:
            stmt = stmt.where(ThesisTopic.status == status)
        if supervisor_id is not None:
            stmt = stmt.where(ThesisTopic.supervisor_id == supervisor_id)
        if major_id is not None:
            stmt = stmt.where(ThesisTopic.major_id == major_id)
        stmt = stmt.order_by(ThesisTopic.id.desc()).offset(skip).limit(limit)
        return list(self.db.execute(stmt).scalars().all())

    def update(self, topic_id: int, fields: dict[str, Any]) -> ThesisTopic | None:
        row = self.get_by_id(topic_id)
        if row is None:
            return None
        allowed = {
            "title",
            "summary",
            "research_field",
            "academic_year",
            "semester",
            "status",
            "max_slots",
            "supervisor_id",
            "major_id",
        }
        for key, value in fields.items():
            if key not in allowed:
                continue
            if value is None and key not in {"summary", "semester", "research_field", "major_id"}:
                continue
            setattr(row, key, value.value if hasattr(value, "value") else value)
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def delete(self, topic_id: int) -> bool:
        row = self.get_by_id(topic_id)
        if row is None:
            return False
        self.db.delete(row)
        self.db.commit()
        return True
