from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from model.database import get_db
from repository.faculty_repository import FacultyRepository
from repository.major_repository import MajorRepository
from schemas.major_schema import MajorCreate, MajorOut, MajorUpdate
from services.errors import ConflictError, NotFoundError
from services.major_service import MajorService


router = APIRouter()


def _svc(db: Session) -> MajorService:
    return MajorService(MajorRepository(db), FacultyRepository(db))


@router.post("", response_model=MajorOut, status_code=status.HTTP_201_CREATED)
def create_major(payload: MajorCreate, db: Session = Depends(get_db)):
    try:
        return _svc(db).create(payload)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router.get("", response_model=list[MajorOut])
def list_majors(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    faculty_id: int | None = Query(default=None, description="Lọc theo khoa"),
    db: Session = Depends(get_db),
):
    try:
        return _svc(db).list(skip=skip, limit=limit, faculty_id=faculty_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.put("/{major_id}", response_model=MajorOut)
def update_major(major_id: int, payload: MajorUpdate, db: Session = Depends(get_db)):
    try:
        return _svc(db).update(major_id, payload)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router.delete("/{major_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_major(major_id: int, db: Session = Depends(get_db)):
    try:
        _svc(db).delete(major_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    return None
