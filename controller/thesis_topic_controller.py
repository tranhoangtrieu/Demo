from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from model.database import get_db
from model.enums import ThesisTopicStatus
from repository.major_repository import MajorRepository
from repository.supervisor_repository import SupervisorRepository
from repository.thesis_topic_repository import ThesisTopicRepository
from schemas.thesis_topic_schema import ThesisTopicCreate, ThesisTopicOut, ThesisTopicUpdate
from services.errors import ConflictError, NotFoundError
from services.thesis_topic_service import ThesisTopicService


router = APIRouter()


def _svc(db: Session) -> ThesisTopicService:
    return ThesisTopicService(
        ThesisTopicRepository(db),
        SupervisorRepository(db),
        MajorRepository(db),
    )


@router.post("", response_model=ThesisTopicOut, status_code=status.HTTP_201_CREATED)
def create_thesis_topic(payload: ThesisTopicCreate, db: Session = Depends(get_db)):
    try:
        return _svc(db).create(payload)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router.get("", response_model=list[ThesisTopicOut])
def list_thesis_topics(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    academic_year: str | None = None,
    status: ThesisTopicStatus | None = None,
    supervisor_id: int | None = None,
    major_id: int | None = None,
    db: Session = Depends(get_db),
):
    return _svc(db).list(
        skip=skip,
        limit=limit,
        academic_year=academic_year,
        status=status,
        supervisor_id=supervisor_id,
        major_id=major_id,
    )


@router.put("/{topic_id}", response_model=ThesisTopicOut)
def update_thesis_topic(
    topic_id: int,
    payload: ThesisTopicUpdate,
    db: Session = Depends(get_db),
):
    try:
        return _svc(db).update(topic_id, payload)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router.delete("/{topic_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_thesis_topic(topic_id: int, db: Session = Depends(get_db)):
    try:
        _svc(db).delete(topic_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    return None
