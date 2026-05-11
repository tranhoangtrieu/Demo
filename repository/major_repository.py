from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from model.major import Major


class MajorRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, *, faculty_id: int, code: str, name: str) -> Major:
        row = Major(faculty_id=faculty_id, code=code, name=name)
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def get_by_id(self, major_id: int) -> Major | None:
        return self.db.get(Major, major_id)

    def list(self, *, skip: int = 0, limit: int = 100, faculty_id: int | None = None) -> list[Major]:
        stmt = select(Major).order_by(Major.id.desc())
        if faculty_id is not None:
            stmt = stmt.where(Major.faculty_id == faculty_id)
        stmt = stmt.offset(skip).limit(limit)
        return list(self.db.execute(stmt).scalars().all())

    def update(self, major_id: int, fields: dict) -> Major | None:
        row = self.get_by_id(major_id)
        if row is None:
            return None
        for key in ("faculty_id", "code", "name"):
            if key in fields:
                setattr(row, key, fields[key])
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def delete(self, major_id: int) -> bool:
        row = self.get_by_id(major_id)
        if row is None:
            return False
        self.db.delete(row)
        self.db.commit()
        return True

    def count(self) -> int:
        return int(self.db.execute(select(func.count()).select_from(Major)).scalar_one())
