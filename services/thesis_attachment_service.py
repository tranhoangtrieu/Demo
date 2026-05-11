from __future__ import annotations

import os
import shutil
import uuid
from pathlib import Path
from typing import Any

from fastapi import UploadFile

from model.thesis_attachment import ThesisAttachment
from repository.thesis_attachment_repository import ThesisAttachmentRepository
from repository.thesis_registration_repository import ThesisRegistrationRepository
from services.errors import BadRequestError, NotFoundError


ALLOWED_KIND = {"pdf", "image", "video", "other"}


def _guess_kind(content_type: str | None, filename: str) -> str:
    ct = (content_type or "").lower()
    name = filename.lower()

    if ct == "application/pdf" or name.endswith(".pdf"):
        return "pdf"
    if ct.startswith("image/") or name.endswith((".png", ".jpg", ".jpeg", ".gif", ".webp")):
        return "image"
    if ct.startswith("video/") or name.endswith((".mp4", ".mov", ".avi", ".mkv", ".webm")):
        return "video"
    return "other"


class ThesisAttachmentService:
    def __init__(
        self,
        repo: ThesisAttachmentRepository,
        registration_repo: ThesisRegistrationRepository,
        *,
        upload_dir: str | None = None,
    ) -> None:
        self.repo = repo
        self.registration_repo = registration_repo
        self.upload_dir = upload_dir or os.getenv("UPLOAD_DIR", "uploads")

    def _ensure_registration(self, thesis_registration_id: int) -> None:
        if self.registration_repo.get_by_id(thesis_registration_id) is None:
            raise NotFoundError("Thesis registration not found")

    def list_attachments(
        self,
        thesis_registration_id: int | None,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> list[ThesisAttachment]:
        if thesis_registration_id is None:
            return self.repo.list_all(skip=skip, limit=limit)
        self._ensure_registration(thesis_registration_id)
        return self.repo.list_by_registration(
            thesis_registration_id, skip=skip, limit=limit
        )

    def get_by_id(self, attachment_id: int) -> ThesisAttachment:
        row = self.repo.get_by_id(attachment_id)
        if row is None:
            raise NotFoundError("Attachment not found")
        return row

    def create_upload(
        self,
        *,
        thesis_registration_id: int,
        file: UploadFile,
        note: str | None = None,
        max_size_bytes: int = 200 * 1024 * 1024,  # 200MB
    ) -> ThesisAttachment:
        self._ensure_registration(thesis_registration_id)

        if file.filename is None or not file.filename.strip():
            raise BadRequestError("Missing filename")

        kind = _guess_kind(file.content_type, file.filename)
        if kind not in ALLOWED_KIND:
            kind = "other"

        # Prepare storage path
        ext = Path(file.filename).suffix
        safe_ext = ext if len(ext) <= 10 else ""
        rel_dir = Path(self.upload_dir) / "thesis" / str(thesis_registration_id)
        rel_dir.mkdir(parents=True, exist_ok=True)

        storage_name = f"{uuid.uuid4().hex}{safe_ext}"
        rel_path = rel_dir / storage_name

        size = 0
        with open(rel_path, "wb") as out:
            while True:
                chunk = file.file.read(1024 * 1024)
                if not chunk:
                    break
                size += len(chunk)
                if size > max_size_bytes:
                    out.close()
                    try:
                        os.remove(rel_path)
                    except OSError:
                        pass
                    raise BadRequestError("File too large")
                out.write(chunk)

        fields: dict[str, Any] = {
            "thesis_registration_id": thesis_registration_id,
            "original_filename": file.filename,
            "content_type": file.content_type,
            "file_size": size,
            "storage_path": str(rel_path).replace("\\", "/"),
            "file_kind": kind,
            "note": note,
        }
        return self.repo.create(fields)

    def delete(self, attachment_id: int) -> None:
        row = self.repo.get_by_id(attachment_id)
        if row is None:
            raise NotFoundError("Attachment not found")

        # delete file on disk first (best-effort)
        try:
            if row.storage_path and os.path.exists(row.storage_path):
                os.remove(row.storage_path)
                # cleanup empty directory
                parent = os.path.dirname(row.storage_path)
                try:
                    if parent and os.path.isdir(parent) and not os.listdir(parent):
                        shutil.rmtree(parent, ignore_errors=True)
                except OSError:
                    pass
        except OSError:
            pass

        self.repo.delete(attachment_id)

