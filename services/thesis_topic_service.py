from __future__ import annotations

from typing import Any

from sqlalchemy.exc import IntegrityError

from model.thesis_topic import ThesisTopic
from repository.major_repository import MajorRepository
from repository.supervisor_repository import SupervisorRepository
from repository.thesis_topic_repository import ThesisTopicRepository
from schemas.thesis_topic_schema import ThesisTopicCreate, ThesisTopicUpdate
from services.errors import ConflictError, NotFoundError


class ThesisTopicService:
    def __init__(
        self,
        repo: ThesisTopicRepository,
        supervisor_repo: SupervisorRepository,
        major_repo: MajorRepository,
    ) -> None:
        self.repo = repo
        self.supervisor_repo = supervisor_repo
        self.major_repo = major_repo

    def _to_row_dict(self, payload: ThesisTopicCreate | ThesisTopicUpdate, *, creating: bool) -> dict[str, Any]:
        data = payload.model_dump(exclude_unset=not creating)
        out: dict[str, Any] = {}
        for k, v in data.items():
            if hasattr(v, "value"):
                out[k] = v.value
            else:
                out[k] = v
        return out

    def create(self, payload: ThesisTopicCreate) -> ThesisTopic:
        if self.supervisor_repo.get_by_id(payload.supervisor_id) is None:
            raise NotFoundError("Supervisor not found")
        if payload.major_id is not None and self.major_repo.get_by_id(payload.major_id) is None:
            raise NotFoundError("Major not found")
        fields = self._to_row_dict(payload, creating=True)
        try:
            return self.repo.create(fields)
        except IntegrityError as e:
            raise ConflictError(str(e)) from e

    def get_by_id(self, topic_id: int) -> ThesisTopic:
        row = self.repo.get_by_id(topic_id)
        if row is None:
            raise NotFoundError("Thesis topic not found")
        return row

    def list(
        self,
        *,
        skip: int = 0,
        limit: int = 100,
        academic_year: str | None = None,
        status=None,
        supervisor_id: int | None = None,
        major_id: int | None = None,
    ) -> list[ThesisTopic]:
        st = None
        if status is not None:
            st = status.value if hasattr(status, "value") else str(status)
        return self.repo.list(
            skip=skip,
            limit=limit,
            academic_year=academic_year,
            status=st,
            supervisor_id=supervisor_id,
            major_id=major_id,
        )

    def update(self, topic_id: int, payload: ThesisTopicUpdate) -> ThesisTopic:
        if not payload.model_dump(exclude_unset=True):
            return self.get_by_id(topic_id)
        data = self._to_row_dict(payload, creating=False)
        if "supervisor_id" in data and data["supervisor_id"] is not None:
            if self.supervisor_repo.get_by_id(data["supervisor_id"]) is None:
                raise NotFoundError("Supervisor not found")
        if "major_id" in data:
            mid = data["major_id"]
            if mid is not None and self.major_repo.get_by_id(mid) is None:
                raise NotFoundError("Major not found")
        try:
            updated = self.repo.update(topic_id, data)
        except IntegrityError as e:
            raise ConflictError(str(e)) from e
        if updated is None:
            raise NotFoundError("Thesis topic not found")
        return updated

    def delete(self, topic_id: int) -> None:
        if not self.repo.delete(topic_id):
            raise NotFoundError("Thesis topic not found")
