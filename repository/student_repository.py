from __future__ import annotations

from typing import Any, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from model.student import Student


class StudentRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self,
        *,
        student_code: Optional[str],
        full_name: str,
        email: Optional[str],
        phone: Optional[str],
        class_name: Optional[str],
        enrollment_year: Optional[int],
        major_id: Optional[int],
    ) -> Student:
        student = Student(
            student_code=student_code,
            full_name=full_name,
            email=email,
            phone=phone,
            class_name=class_name,
            enrollment_year=enrollment_year,
            major_id=major_id,
        )
        self.db.add(student)
        self.db.commit()
        self.db.refresh(student)
        return student

    def get_by_id(self, student_id: int) -> Student | None:
        return self.db.get(Student, student_id)

    def list(self, *, skip: int = 0, limit: int = 100) -> list[Student]:
        stmt = select(Student).order_by(Student.id.desc()).offset(skip).limit(limit)
        return list(self.db.execute(stmt).scalars().all())

    def update_fields(self, student_id: int, fields: dict[str, Any]) -> Student | None:
        student = self.get_by_id(student_id)
        if student is None:
            return None
        for key, value in fields.items():
            setattr(student, key, value)
        self.db.add(student)
        self.db.commit()
        self.db.refresh(student)
        return student

    def delete(self, student_id: int) -> bool:
        student = self.get_by_id(student_id)
        if student is None:
            return False
        self.db.delete(student)
        self.db.commit()
        return True
