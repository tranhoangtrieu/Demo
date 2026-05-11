from __future__ import annotations

from sqlalchemy.exc import IntegrityError

from model.supervisor import Supervisor
from repository.faculty_repository import FacultyRepository
from repository.supervisor_repository import SupervisorRepository
from schemas.supervisor_schema import SupervisorCreate, SupervisorUpdate
from services.errors import ConflictError, NotFoundError


class SupervisorService:
    def __init__(self, repo: SupervisorRepository, faculty_repo: FacultyRepository) -> None:
        self.repo = repo
        self.faculty_repo = faculty_repo

    def create(self, payload: SupervisorCreate) -> Supervisor:
        if payload.faculty_id is not None and self.faculty_repo.get_by_id(payload.faculty_id) is None:
            raise NotFoundError("Faculty not found")
        try:
            return self.repo.create(
                faculty_id=payload.faculty_id,
                full_name=payload.full_name,
                email=str(payload.email) if payload.email is not None else None,
                phone=payload.phone,
                academic_title=payload.academic_title,
            )
        except IntegrityError:
            raise ConflictError("Supervisor email already exists")

    def get_by_id(self, supervisor_id: int) -> Supervisor:
        row = self.repo.get_by_id(supervisor_id)
        if row is None:
            raise NotFoundError("Supervisor not found")
        return row

    def list(
        self, *, skip: int = 0, limit: int = 100, faculty_id: int | None = None
    ) -> list[Supervisor]:
        if faculty_id is not None and self.faculty_repo.get_by_id(faculty_id) is None:
            raise NotFoundError("Faculty not found")
        return self.repo.list(skip=skip, limit=limit, faculty_id=faculty_id)

    def update(self, supervisor_id: int, payload: SupervisorUpdate) -> Supervisor:
        data = payload.model_dump(exclude_unset=True)
        if "email" in data and data["email"] is not None:
            data["email"] = str(data["email"])
        if "faculty_id" in data and data["faculty_id"] is not None:
            if self.faculty_repo.get_by_id(data["faculty_id"]) is None:
                raise NotFoundError("Faculty not found")
        if not data:
            return self.get_by_id(supervisor_id)
        try:
            updated = self.repo.update(supervisor_id, data)
        except IntegrityError:
            raise ConflictError("Supervisor email already exists")
        if updated is None:
            raise NotFoundError("Supervisor not found")
        return updated

    def delete(self, supervisor_id: int) -> None:
        if not self.repo.delete(supervisor_id):
            raise NotFoundError("Supervisor not found")
