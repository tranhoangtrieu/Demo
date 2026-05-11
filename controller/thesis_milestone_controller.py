from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from model.database import get_db
from repository.thesis_milestone_repository import ThesisMilestoneRepository
from repository.thesis_registration_repository import ThesisRegistrationRepository
from schemas.thesis_milestone_schema import ThesisMilestoneCreate, ThesisMilestoneOut
from services.errors import ConflictError, NotFoundError
from services.thesis_milestone_service import ThesisMilestoneService


router = APIRouter()


def _svc(db: Session) -> ThesisMilestoneService:
    return ThesisMilestoneService(
        ThesisMilestoneRepository(db),
        ThesisRegistrationRepository(db),
    )


@router.post("", response_model=ThesisMilestoneOut, status_code=status.HTTP_201_CREATED)
def create_milestone(payload: ThesisMilestoneCreate, db: Session = Depends(get_db)):
    try:
        return _svc(db).create(payload)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router.get("", response_model=list[ThesisMilestoneOut])
def list_milestones(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    thesis_registration_id: int | None = None,
    db: Session = Depends(get_db),
):
    return _svc(db).list(
        skip=skip, limit=limit, thesis_registration_id=thesis_registration_id
    )


@router.delete("/{milestone_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_milestone(milestone_id: int, db: Session = Depends(get_db)):
    try:
        _svc(db).delete(milestone_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    return None
