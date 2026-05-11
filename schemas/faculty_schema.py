from __future__ import annotations

import datetime

from pydantic import BaseModel, ConfigDict, Field


class FacultyCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {"code": "CNTT", "name": "Cong nghe thong tin"},
        }
    )

    code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=200)


class FacultyUpdate(BaseModel):
    code: str | None = Field(default=None, min_length=1, max_length=50)
    name: str | None = Field(default=None, min_length=1, max_length=200)


class FacultyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    created_at: datetime.datetime
