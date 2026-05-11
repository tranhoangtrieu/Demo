from __future__ import annotations

from typing import Any

from sqlalchemy.exc import IntegrityError

from model.enums import RegistrationStatus
from model.thesis_registration import ThesisRegistration
from repository.student_repository import StudentRepository
from repository.thesis_registration_repository import ThesisRegistrationRepository
from repository.thesis_topic_repository import ThesisTopicRepository
from schemas.thesis_registration_schema import ThesisRegistrationCreate, ThesisRegistrationUpdate
from services.errors import BadRequestError, ConflictError, NotFoundError


class ThesisRegistrationService:
    def __init__(
        self,
        repo: ThesisRegistrationRepository,
        topic_repo: ThesisTopicRepository,
        student_repo: StudentRepository,
    ) -> None:
        self.repo = repo
        self.topic_repo = topic_repo
        self.student_repo = student_repo

    def _normalize(self, data: dict[str, Any]) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for k, v in data.items():
            if hasattr(v, "value"):
                out[k] = v.value
            else:
                out[k] = v
        return out

    def _ensure_refs(self, thesis_topic_id: int, student_id: int) -> None:
        if self.topic_repo.get_by_id(thesis_topic_id) is None:
            raise NotFoundError("Thesis topic not found")
        if self.student_repo.get_by_id(student_id) is None:
            raise NotFoundError("Student not found")

    def _ensure_slots_for_approve(
        self,
        thesis_topic_id: int,
        *,
        previous_status: str | None,
        new_status: str,
    ) -> None:
        if new_status != RegistrationStatus.APPROVED.value:
            return
        if previous_status == RegistrationStatus.APPROVED.value:
            return
        topic = self.topic_repo.get_by_id(thesis_topic_id)
        if topic is None:
            raise NotFoundError("Thesis topic not found")
        used = self.repo.count_approved_for_topic(thesis_topic_id)
        if used >= topic.max_slots:
            raise BadRequestError("No free slots for this thesis topic")

    def create(self, payload: ThesisRegistrationCreate) -> ThesisRegistration:
        self._ensure_refs(payload.thesis_topic_id, payload.student_id)
        if self.repo.exists_pair(payload.thesis_topic_id, payload.student_id):
            raise ConflictError("Student already registered for this thesis topic")
        data = self._normalize(payload.model_dump())
        self._ensure_slots_for_approve(
            payload.thesis_topic_id,
            previous_status=None,
            new_status=data["status"],
        )
        try:
            return self.repo.create(data)
        except IntegrityError as e:
            raise ConflictError("Registration already exists or invalid reference") from e

    def get_by_id(self, registration_id: int) -> ThesisRegistration:
        row = self.repo.get_by_id(registration_id)
        if row is None:
            raise NotFoundError("Thesis registration not found")
        return row

    def list(
        self,
        *,
        skip: int = 0,
        limit: int = 100,
        thesis_topic_id: int | None = None,
        student_id: int | None = None,
        status=None,
    ) -> list[ThesisRegistration]:
        st = None
        if status is not None:
            st = status.value if hasattr(status, "value") else str(status)
        return self.repo.list(
            skip=skip,
            limit=limit,
            thesis_topic_id=thesis_topic_id,
            student_id=student_id,
            status=st,
        )

    def update(self, registration_id: int, payload: ThesisRegistrationUpdate) -> ThesisRegistration:
        existing = self.repo.get_by_id(registration_id)
        if existing is None:
            raise NotFoundError("Thesis registration not found")
        data = self._normalize(payload.model_dump(exclude_unset=True))
        if not data:
            return existing
        new_topic = data.get("thesis_topic_id", existing.thesis_topic_id)
        new_student = data.get("student_id", existing.student_id)
        self._ensure_refs(new_topic, new_student)
        if self.repo.exists_pair(new_topic, new_student, exclude_id=registration_id):
            raise ConflictError("Student already registered for this thesis topic")
        next_status = data.get("status", existing.status)
        self._ensure_slots_for_approve(
            new_topic,
            previous_status=existing.status,
            new_status=next_status,
        )
        try:
            updated = self.repo.update(registration_id, data)
        except IntegrityError as e:
            raise ConflictError("Registration update conflict") from e
        if updated is None:
            raise NotFoundError("Thesis registration not found")
        return updated

    def delete(self, registration_id: int) -> None:
        if not self.repo.delete(registration_id):
            raise NotFoundError("Thesis registration not found")
