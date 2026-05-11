from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from model.database import get_db
from model.enums import RegistrationStatus
from repository.student_repository import StudentRepository
from repository.thesis_registration_repository import ThesisRegistrationRepository
from repository.thesis_topic_repository import ThesisTopicRepository
from schemas.thesis_registration_schema import (
    ThesisRegistrationCreate,
    ThesisRegistrationOut,
    ThesisRegistrationUpdate,
)
from services.errors import BadRequestError, ConflictError, NotFoundError
from services.thesis_registration_service import ThesisRegistrationService


router = APIRouter()


def _svc(db: Session) -> ThesisRegistrationService:
    return ThesisRegistrationService(
        ThesisRegistrationRepository(db),
        ThesisTopicRepository(db),
        StudentRepository(db),
    )


@router.post("", response_model=ThesisRegistrationOut, status_code=status.HTTP_201_CREATED)
def create_registration(payload: ThesisRegistrationCreate, db: Session = Depends(get_db)):
    try:
        return _svc(db).create(payload)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except BadRequestError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("", response_model=list[ThesisRegistrationOut])
def list_registrations(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    thesis_topic_id: int | None = None,
    student_id: int | None = None,
    status: RegistrationStatus | None = None,
    db: Session = Depends(get_db),
):
    return _svc(db).list(
        skip=skip,
        limit=limit,
        thesis_topic_id=thesis_topic_id,
        student_id=student_id,
        status=status,
    )


@router.put("/{registration_id}", response_model=ThesisRegistrationOut)
def update_registration(
    registration_id: int,
    payload: ThesisRegistrationUpdate,
    db: Session = Depends(get_db),
):
    try:
        return _svc(db).update(registration_id, payload)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except BadRequestError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/{registration_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_registration(registration_id: int, db: Session = Depends(get_db)):
    try:
        _svc(db).delete(registration_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    return None
