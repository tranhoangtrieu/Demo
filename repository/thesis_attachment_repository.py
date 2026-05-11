from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from model.thesis_attachment import ThesisAttachment


class ThesisAttachmentRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, fields: dict[str, Any]) -> ThesisAttachment:
        row = ThesisAttachment(**fields)
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def get_by_id(self, attachment_id: int) -> ThesisAttachment | None:
        return self.db.get(ThesisAttachment, attachment_id)

    def list_by_registration(
        self,
        thesis_registration_id: int,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> list[ThesisAttachment]:
        stmt = (
            select(ThesisAttachment)
            .where(ThesisAttachment.thesis_registration_id == thesis_registration_id)
            .order_by(ThesisAttachment.id.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.execute(stmt).scalars().all())

    def list_all(self, *, skip: int = 0, limit: int = 100) -> list[ThesisAttachment]:
        stmt = (
            select(ThesisAttachment)
            .order_by(ThesisAttachment.id.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.execute(stmt).scalars().all())

    def delete(self, attachment_id: int) -> bool:
        row = self.get_by_id(attachment_id)
        if row is None:
            return False
        self.db.delete(row)
        self.db.commit()
        return True

