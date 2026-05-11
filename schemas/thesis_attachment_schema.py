from __future__ import annotations

import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class ThesisAttachmentCreateMeta(BaseModel):
    thesis_registration_id: int
    note: Optional[str] = None


class ThesisAttachmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    thesis_registration_id: int
    original_filename: str
    content_type: Optional[str] = None
    file_size: int
    storage_path: str
    file_kind: str
    note: Optional[str] = None
    uploaded_at: datetime.datetime

