from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from model.faculty import Faculty


class FacultyRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, *, code: str, name: str) -> Faculty:
        row = Faculty(code=code, name=name)
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def get_by_id(self, faculty_id: int) -> Faculty | None:
        return self.db.get(Faculty, faculty_id)

    def list(self, *, skip: int = 0, limit: int = 100) -> list[Faculty]:
        stmt = select(Faculty).order_by(Faculty.id.desc()).offset(skip).limit(limit)
        return list(self.db.execute(stmt).scalars().all())

    def update(self, faculty_id: int, fields: dict) -> Faculty | None:
        row = self.get_by_id(faculty_id)
        if row is None:
            return None
        for key in ("code", "name"):
            if key in fields:
                setattr(row, key, fields[key])
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def delete(self, faculty_id: int) -> bool:
        row = self.get_by_id(faculty_id)
        if row is None:
            return False
        self.db.delete(row)
        self.db.commit()
        return True

    def count(self) -> int:
        return int(self.db.execute(select(func.count()).select_from(Faculty)).scalar_one())
