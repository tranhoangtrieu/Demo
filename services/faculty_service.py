from __future__ import annotations

from sqlalchemy.exc import IntegrityError

from model.faculty import Faculty
from repository.faculty_repository import FacultyRepository
from schemas.faculty_schema import FacultyCreate, FacultyUpdate
from services.errors import ConflictError, NotFoundError


class FacultyService:
    def __init__(self, repo: FacultyRepository) -> None:
        self.repo = repo

    def create(self, payload: FacultyCreate) -> Faculty:
        try:
            return self.repo.create(code=payload.code, name=payload.name)
        except IntegrityError:
            raise ConflictError("Faculty code already exists")

    def get_by_id(self, faculty_id: int) -> Faculty:
        row = self.repo.get_by_id(faculty_id)
        if row is None:
            raise NotFoundError("Faculty not found")
        return row

    def list(self, *, skip: int = 0, limit: int = 100) -> list[Faculty]:
        return self.repo.list(skip=skip, limit=limit)

    def update(self, faculty_id: int, payload: FacultyUpdate) -> Faculty:
        data = payload.model_dump(exclude_unset=True)
        if not data:
            return self.get_by_id(faculty_id)
        try:
            updated = self.repo.update(faculty_id, data)
        except IntegrityError:
            raise ConflictError("Faculty code already exists")
        if updated is None:
            raise NotFoundError("Faculty not found")
        return updated

    def delete(self, faculty_id: int) -> None:
        if not self.repo.delete(faculty_id):
            raise NotFoundError("Faculty not found")
