from __future__ import annotations

from sqlalchemy.exc import IntegrityError

from model.major import Major
from repository.faculty_repository import FacultyRepository
from repository.major_repository import MajorRepository
from schemas.major_schema import MajorCreate, MajorUpdate
from services.errors import ConflictError, NotFoundError


class MajorService:
    def __init__(self, repo: MajorRepository, faculty_repo: FacultyRepository) -> None:
        self.repo = repo
        self.faculty_repo = faculty_repo

    def create(self, payload: MajorCreate) -> Major:
        if self.faculty_repo.get_by_id(payload.faculty_id) is None:
            raise NotFoundError("Faculty not found")
        try:
            return self.repo.create(
                faculty_id=payload.faculty_id, code=payload.code, name=payload.name
            )
        except IntegrityError:
            raise ConflictError("Major code already exists for this faculty")

    def get_by_id(self, major_id: int) -> Major:
        row = self.repo.get_by_id(major_id)
        if row is None:
            raise NotFoundError("Major not found")
        return row

    def list(
        self, *, skip: int = 0, limit: int = 100, faculty_id: int | None = None
    ) -> list[Major]:
        if faculty_id is not None and self.faculty_repo.get_by_id(faculty_id) is None:
            raise NotFoundError("Faculty not found")
        return self.repo.list(skip=skip, limit=limit, faculty_id=faculty_id)

    def update(self, major_id: int, payload: MajorUpdate) -> Major:
        data = payload.model_dump(exclude_unset=True)
        if "faculty_id" in data and data["faculty_id"] is not None:
            if self.faculty_repo.get_by_id(data["faculty_id"]) is None:
                raise NotFoundError("Faculty not found")
        if not data:
            return self.get_by_id(major_id)
        try:
            updated = self.repo.update(major_id, data)
        except IntegrityError:
            raise ConflictError("Major code already exists for this faculty")
        if updated is None:
            raise NotFoundError("Major not found")
        return updated

    def delete(self, major_id: int) -> None:
        if not self.repo.delete(major_id):
            raise NotFoundError("Major not found")
