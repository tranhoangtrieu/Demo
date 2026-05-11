from __future__ import annotations

import datetime

from pydantic import BaseModel, ConfigDict, Field


class MajorCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "faculty_id": 1,
                "code": "SE",
                "name": "Ky thuat phan mem",
            },
        }
    )

    faculty_id: int
    code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=200)


class MajorUpdate(BaseModel):
    faculty_id: int | None = None
    code: str | None = Field(default=None, min_length=1, max_length=50)
    name: str | None = Field(default=None, min_length=1, max_length=200)


class MajorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    faculty_id: int
    code: str
    name: str
    created_at: datetime.datetime
