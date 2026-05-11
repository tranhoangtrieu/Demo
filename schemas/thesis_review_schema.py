from __future__ import annotations

import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ThesisReviewCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "thesis_registration_id": 1,
                "reviewer_name": "Hoi dong tham dinh",
                "score": 8.5,
                "comment": "Dat yeu cau",
                "supervisor_id": 1,
            },
        }
    )

    thesis_registration_id: int
    reviewer_name: str = Field(min_length=1, max_length=200)
    score: Optional[float] = Field(default=None, ge=0, le=10)
    comment: Optional[str] = None
    supervisor_id: Optional[int] = None


class ThesisReviewOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    thesis_registration_id: int
    reviewer_name: str
    score: Optional[float] = None
    comment: Optional[str] = None
    reviewed_at: datetime.datetime
    supervisor_id: Optional[int] = None
