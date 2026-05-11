from __future__ import annotations

from sqlalchemy.exc import IntegrityError

from model.thesis_milestone import ThesisMilestone
from repository.thesis_milestone_repository import ThesisMilestoneRepository
from repository.thesis_registration_repository import ThesisRegistrationRepository
from schemas.thesis_milestone_schema import ThesisMilestoneCreate
from services.errors import ConflictError, NotFoundError


class ThesisMilestoneService:
    def __init__(
        self,
        repo: ThesisMilestoneRepository,
        registration_repo: ThesisRegistrationRepository,
    ) -> None:
        self.repo = repo
        self.registration_repo = registration_repo

    def create(self, payload: ThesisMilestoneCreate) -> ThesisMilestone:
        if self.registration_repo.get_by_id(payload.thesis_registration_id) is None:
            raise NotFoundError("Thesis registration not found")
        fields = payload.model_dump()
        try:
            return self.repo.create(fields)
        except IntegrityError as e:
            raise ConflictError(str(e)) from e

    def get_by_id(self, milestone_id: int) -> ThesisMilestone:
        row = self.repo.get_by_id(milestone_id)
        if row is None:
            raise NotFoundError("Thesis milestone not found")
        return row

    def list(
        self,
        *,
        skip: int = 0,
        limit: int = 100,
        thesis_registration_id: int | None = None,
    ) -> list[ThesisMilestone]:
        return self.repo.list(
            skip=skip, limit=limit, thesis_registration_id=thesis_registration_id
        )

    def delete(self, milestone_id: int) -> None:
        if not self.repo.delete(milestone_id):
            raise NotFoundError("Thesis milestone not found")
