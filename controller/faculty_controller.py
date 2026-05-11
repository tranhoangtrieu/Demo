from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from model.database import get_db
from repository.faculty_repository import FacultyRepository
from schemas.faculty_schema import FacultyCreate, FacultyOut, FacultyUpdate
from services.errors import ConflictError, NotFoundError
from services.faculty_service import FacultyService


router = APIRouter()


@router.post("", response_model=FacultyOut, status_code=status.HTTP_201_CREATED)
def create_faculty(payload: FacultyCreate, db: Session = Depends(get_db)):
    service = FacultyService(FacultyRepository(db))
    try:
        return service.create(payload)
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router.get("", response_model=list[FacultyOut])
def list_faculties(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    service = FacultyService(FacultyRepository(db))
    return service.list(skip=skip, limit=limit)


@router.put("/{faculty_id}", response_model=FacultyOut)
def update_faculty(
    faculty_id: int,
    payload: FacultyUpdate,
    db: Session = Depends(get_db),
):
    service = FacultyService(FacultyRepository(db))
    try:
        return service.update(faculty_id, payload)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router.delete("/{faculty_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_faculty(faculty_id: int, db: Session = Depends(get_db)):
    service = FacultyService(FacultyRepository(db))
    try:
        service.delete(faculty_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    return None
