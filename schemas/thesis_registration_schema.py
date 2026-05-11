from __future__ import annotations

import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from model.enums import RegistrationStatus


class ThesisRegistrationCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "thesis_topic_id": 1,
                "student_id": 1,
                "status": "pending",
                "note": "Dang ky de tai",
            },
        }
    )

    thesis_topic_id: int
    student_id: int
    status: RegistrationStatus = RegistrationStatus.PENDING
    note: Optional[str] = None


class ThesisRegistrationUpdate(BaseModel):
    thesis_topic_id: Optional[int] = None
    student_id: Optional[int] = None
    status: Optional[RegistrationStatus] = None
    note: Optional[str] = None


class ThesisRegistrationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    thesis_topic_id: int
    student_id: int
    status: str
    note: Optional[str] = None
    registered_at: datetime.datetime

    @field_validator("status", mode="before")
    @classmethod
    def coerce_status(cls, v: Any) -> str:
        return v.value if hasattr(v, "value") else str(v)
