from __future__ import annotations

import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from model.enums import ThesisTopicStatus


class ThesisTopicCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Ung dung web quan ly thu vien",
                "summary": "Xay dung he thong full-stack",
                "research_field": "Web",
                "academic_year": "2025-2026",
                "semester": "HK1",
                "status": "open",
                "max_slots": 3,
                "supervisor_id": 1,
                "major_id": 1,
            },
        }
    )

    title: str = Field(min_length=1, max_length=500)
    summary: Optional[str] = None
    research_field: Optional[str] = Field(default=None, max_length=200)
    academic_year: str = Field(min_length=1, max_length=20)
    semester: Optional[str] = Field(default=None, max_length=50)
    status: ThesisTopicStatus = ThesisTopicStatus.DRAFT
    max_slots: int = Field(ge=1, le=50, default=1)
    supervisor_id: int
    major_id: Optional[int] = None


class ThesisTopicUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=500)
    summary: Optional[str] = None
    research_field: Optional[str] = Field(default=None, max_length=200)
    academic_year: Optional[str] = Field(default=None, min_length=1, max_length=20)
    semester: Optional[str] = Field(default=None, max_length=50)
    status: Optional[ThesisTopicStatus] = None
    max_slots: Optional[int] = Field(default=None, ge=1, le=50)
    supervisor_id: Optional[int] = None
    major_id: Optional[int] = None


class ThesisTopicOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    summary: Optional[str] = None
    research_field: Optional[str] = None
    academic_year: str
    semester: Optional[str] = None
    status: str
    max_slots: int
    supervisor_id: int
    major_id: Optional[int] = None
    created_at: datetime.datetime

    @field_validator("status", mode="before")
    @classmethod
    def coerce_status(cls, v: Any) -> str:
        return v.value if hasattr(v, "value") else str(v)

