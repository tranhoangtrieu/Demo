from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from model.database import get_db
from repository.supervisor_repository import SupervisorRepository
from repository.thesis_registration_repository import ThesisRegistrationRepository
from repository.thesis_review_repository import ThesisReviewRepository
from schemas.thesis_review_schema import ThesisReviewCreate, ThesisReviewOut
from services.errors import ConflictError, NotFoundError
from services.thesis_review_service import ThesisReviewService


router = APIRouter()


def _svc(db: Session) -> ThesisReviewService:
    return ThesisReviewService(
        ThesisReviewRepository(db),
        ThesisRegistrationRepository(db),
        SupervisorRepository(db),
    )


@router.post("", response_model=ThesisReviewOut, status_code=status.HTTP_201_CREATED)
def create_review(payload: ThesisReviewCreate, db: Session = Depends(get_db)):
    try:
        return _svc(db).create(payload)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router.get("", response_model=list[ThesisReviewOut])
def list_reviews(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    thesis_registration_id: int | None = None,
    db: Session = Depends(get_db),
):
    return _svc(db).list(
        skip=skip, limit=limit, thesis_registration_id=thesis_registration_id
    )


@router.delete("/{review_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_review(review_id: int, db: Session = Depends(get_db)):
    try:
        _svc(db).delete(review_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    return None
