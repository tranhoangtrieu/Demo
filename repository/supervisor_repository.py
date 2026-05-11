from __future__ import annotations

from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from model.supervisor import Supervisor


class SupervisorRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self,
        *,
        faculty_id: int | None,
        full_name: str,
        email: str | None,
        phone: str | None,
        academic_title: str | None,
    ) -> Supervisor:
        row = Supervisor(
            faculty_id=faculty_id,
            full_name=full_name,
            email=email,
            phone=phone,
            academic_title=academic_title,
        )
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def get_by_id(self, supervisor_id: int) -> Supervisor | None:
        return self.db.get(Supervisor, supervisor_id)

    def list(
        self, *, skip: int = 0, limit: int = 100, faculty_id: int | None = None
    ) -> list[Supervisor]:
        stmt = select(Supervisor).order_by(Supervisor.id.desc())
        if faculty_id is not None:
            stmt = stmt.where(Supervisor.faculty_id == faculty_id)
        stmt = stmt.offset(skip).limit(limit)
        return list(self.db.execute(stmt).scalars().all())

    def update(self, supervisor_id: int, fields: dict[str, Any]) -> Supervisor | None:
        row = self.get_by_id(supervisor_id)
        if row is None:
            return None
        allowed = {"faculty_id", "full_name", "email", "phone", "academic_title"}
        for key, value in fields.items():
            if key in allowed:
                setattr(row, key, value)
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def delete(self, supervisor_id: int) -> bool:
        row = self.get_by_id(supervisor_id)
        if row is None:
            return False
        self.db.delete(row)
        self.db.commit()
        return True

    def count(self) -> int:
        return int(self.db.execute(select(func.count()).select_from(Supervisor)).scalar_one())
