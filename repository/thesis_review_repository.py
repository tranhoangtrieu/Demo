from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from model.thesis_review import ThesisReview


class ThesisReviewRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, fields: dict[str, Any]) -> ThesisReview:
        row = ThesisReview(**fields)
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def get_by_id(self, review_id: int) -> ThesisReview | None:
        return self.db.get(ThesisReview, review_id)

    def list(
        self,
        *,
        skip: int = 0,
        limit: int = 100,
        thesis_registration_id: int | None = None,
    ) -> list[ThesisReview]:
        stmt = select(ThesisReview)
        if thesis_registration_id is not None:
            stmt = stmt.where(ThesisReview.thesis_registration_id == thesis_registration_id)
        stmt = stmt.order_by(ThesisReview.reviewed_at.desc()).offset(skip).limit(limit)
        return list(self.db.execute(stmt).scalars().all())

    def delete(self, review_id: int) -> bool:
        row = self.get_by_id(review_id)
        if row is None:
            return False
        self.db.delete(row)
        self.db.commit()
        return True
