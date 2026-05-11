from __future__ import annotations

import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ThesisMilestoneCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "thesis_registration_id": 1,
                "title": "Bao cao tien do dot 1",
                "sort_order": 1,
                "due_date": "2026-06-15",
                "completed_at": None,
                "note": "Chuan bi slide",
            },
        }
    )

    thesis_registration_id: int
    title: str = Field(min_length=1, max_length=300)
    sort_order: int = 0
    due_date: Optional[datetime.date] = None
    completed_at: Optional[datetime.datetime] = None
    note: Optional[str] = None


class ThesisMilestoneOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    thesis_registration_id: int
    title: str
    sort_order: int
    due_date: Optional[datetime.date] = None
    completed_at: Optional[datetime.datetime] = None
    note: Optional[str] = None
    created_at: datetime.datetime
