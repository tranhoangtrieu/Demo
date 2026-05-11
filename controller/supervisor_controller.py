from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from model.database import get_db
from repository.faculty_repository import FacultyRepository
from repository.supervisor_repository import SupervisorRepository
from schemas.supervisor_schema import SupervisorCreate, SupervisorOut, SupervisorUpdate
from services.errors import ConflictError, NotFoundError
from services.supervisor_service import SupervisorService


router = APIRouter()


def _svc(db: Session) -> SupervisorService:
    return SupervisorService(SupervisorRepository(db), FacultyRepository(db))


@router.post("", response_model=SupervisorOut, status_code=status.HTTP_201_CREATED)
def create_supervisor(payload: SupervisorCreate, db: Session = Depends(get_db)):
    try:
        return _svc(db).create(payload)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router.get("", response_model=list[SupervisorOut])
def list_supervisors(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    faculty_id: int | None = Query(default=None, description="Lọc theo khoa"),
    db: Session = Depends(get_db),
):
    try:
        return _svc(db).list(skip=skip, limit=limit, faculty_id=faculty_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get("/{supervisor_id}", response_model=SupervisorOut)
def get_supervisor(supervisor_id: int, db: Session = Depends(get_db)):
    try:
        return _svc(db).get_by_id(supervisor_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.put("/{supervisor_id}", response_model=SupervisorOut)
def update_supervisor(
    supervisor_id: int,
    payload: SupervisorUpdate,
    db: Session = Depends(get_db),
):
    try:
        return _svc(db).update(supervisor_id, payload)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router.delete("/{supervisor_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_supervisor(supervisor_id: int, db: Session = Depends(get_db)):
    try:
        _svc(db).delete(supervisor_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    return None
