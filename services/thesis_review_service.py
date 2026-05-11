from __future__ import annotations

from typing import Any

from sqlalchemy.exc import IntegrityError

from model.thesis_review import ThesisReview
from repository.thesis_registration_repository import ThesisRegistrationRepository
from repository.supervisor_repository import SupervisorRepository
from repository.thesis_review_repository import ThesisReviewRepository
from schemas.thesis_review_schema import ThesisReviewCreate
from services.errors import ConflictError, NotFoundError


class ThesisReviewService:
    def __init__(
        self,
        repo: ThesisReviewRepository,
        registration_repo: ThesisRegistrationRepository,
        supervisor_repo: SupervisorRepository,
    ) -> None:
        self.repo = repo
        self.registration_repo = registration_repo
        self.supervisor_repo = supervisor_repo

    def create(self, payload: ThesisReviewCreate) -> ThesisReview:
        if self.registration_repo.get_by_id(payload.thesis_registration_id) is None:
            raise NotFoundError("Thesis registration not found")
        if payload.supervisor_id is not None and self.supervisor_repo.get_by_id(payload.supervisor_id) is None:
            raise NotFoundError("Supervisor not found")
        fields: dict[str, Any] = payload.model_dump()
        try:
            return self.repo.create(fields)
        except IntegrityError as e:
            raise ConflictError(str(e)) from e

    def get_by_id(self, review_id: int) -> ThesisReview:
        row = self.repo.get_by_id(review_id)
        if row is None:
            raise NotFoundError("Thesis review not found")
        return row

    def list(
        self,
        *,
        skip: int = 0,
        limit: int = 100,
        thesis_registration_id: int | None = None,
    ) -> list[ThesisReview]:
        return self.repo.list(
            skip=skip, limit=limit, thesis_registration_id=thesis_registration_id
        )

    def delete(self, review_id: int) -> None:
        if not self.repo.delete(review_id):
            raise NotFoundError("Thesis review not found")
