from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from model.thesis_milestone import ThesisMilestone


class ThesisMilestoneRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, fields: dict[str, Any]) -> ThesisMilestone:
        row = ThesisMilestone(**fields)
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def get_by_id(self, milestone_id: int) -> ThesisMilestone | None:
        return self.db.get(ThesisMilestone, milestone_id)

    def list(
        self,
        *,
        skip: int = 0,
        limit: int = 100,
        thesis_registration_id: int | None = None,
    ) -> list[ThesisMilestone]:
        stmt = select(ThesisMilestone)
        if thesis_registration_id is not None:
            stmt = stmt.where(ThesisMilestone.thesis_registration_id == thesis_registration_id)
        stmt = stmt.order_by(ThesisMilestone.sort_order.asc(), ThesisMilestone.id.asc()).offset(
            skip
        ).limit(limit)
        return list(self.db.execute(stmt).scalars().all())

    def delete(self, milestone_id: int) -> bool:
        row = self.get_by_id(milestone_id)
        if row is None:
            return False
        self.db.delete(row)
        self.db.commit()
        return True
