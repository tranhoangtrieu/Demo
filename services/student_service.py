from __future__ import annotations

from sqlalchemy.exc import IntegrityError

from model.student import Student
from repository.student_repository import StudentRepository
from schemas.student_schema import StudentCreate, StudentUpdate
from services.errors import ConflictError, NotFoundError


class StudentService:
    def __init__(self, repo: StudentRepository) -> None:
        self.repo = repo

    def create(self, payload: StudentCreate) -> Student:
        try:
            return self.repo.create(
                student_code=payload.student_code,
                full_name=payload.full_name,
                email=str(payload.email) if payload.email is not None else None,
                phone=payload.phone,
                class_name=payload.class_name,
                enrollment_year=payload.enrollment_year,
                major_id=payload.major_id,
            )
        except IntegrityError:
            raise ConflictError("Student code or email already exists")

    def get_by_id(self, student_id: int) -> Student:
        student = self.repo.get_by_id(student_id)
        if student is None:
            raise NotFoundError("Student not found")
        return student

    def list(self, *, skip: int = 0, limit: int = 100) -> list[Student]:
        return self.repo.list(skip=skip, limit=limit)

    def update(self, student_id: int, payload: StudentUpdate) -> Student:
        data = payload.model_dump(exclude_unset=True)
        if "email" in data and data["email"] is not None:
            data["email"] = str(data["email"])
        if not data:
            return self.get_by_id(student_id)
        try:
            updated = self.repo.update_fields(student_id, data)
        except IntegrityError:
            raise ConflictError("Student code or email already exists")
        if updated is None:
            raise NotFoundError("Student not found")
        return updated

    def delete(self, student_id: int) -> None:
        deleted = self.repo.delete(student_id)
        if not deleted:
            raise NotFoundError("Student not found")
