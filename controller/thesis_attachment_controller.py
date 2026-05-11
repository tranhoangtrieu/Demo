from __future__ import annotations

import os

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from model.database import get_db
from repository.thesis_attachment_repository import ThesisAttachmentRepository
from repository.thesis_registration_repository import ThesisRegistrationRepository
from schemas.thesis_attachment_schema import ThesisAttachmentOut
from services.errors import BadRequestError, NotFoundError
from services.thesis_attachment_service import ThesisAttachmentService


router = APIRouter()


def _svc(db: Session) -> ThesisAttachmentService:
    return ThesisAttachmentService(
        ThesisAttachmentRepository(db),
        ThesisRegistrationRepository(db),
    )


@router.post(
    "",
    response_model=ThesisAttachmentOut,
    status_code=status.HTTP_201_CREATED,
)
def upload_attachment(
    thesis_registration_id: int = Form(...),
    file: UploadFile = File(...),
    note: str | None = Form(default=None),
    db: Session = Depends(get_db),
):
    try:
        return _svc(db).create_upload(
            thesis_registration_id=thesis_registration_id,
            file=file,
            note=note,
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except BadRequestError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("", response_model=list[ThesisAttachmentOut])
def list_attachments(
    thesis_registration_id: int | None = Query(
        default=None,
        description="Filter by thesis_registration_id; omit to return all rows (still uses skip/limit).",
    ),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    try:
        return _svc(db).list_attachments(
            thesis_registration_id, skip=skip, limit=limit
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get("/{attachment_id}/download")
def download_attachment(attachment_id: int, db: Session = Depends(get_db)):
    try:
        row = _svc(db).get_by_id(attachment_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    path = row.storage_path
    if not path or not os.path.exists(path):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found on disk")
    return FileResponse(
        path,
        media_type=row.content_type or "application/octet-stream",
        filename=row.original_filename,
    )


@router.delete("/{attachment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_attachment(attachment_id: int, db: Session = Depends(get_db)):
    try:
        _svc(db).delete(attachment_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    return None

