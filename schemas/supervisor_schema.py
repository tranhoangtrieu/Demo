from __future__ import annotations

import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class SupervisorCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "faculty_id": 1,
                "full_name": "Nguyen Van A",
                "email": "nguyenvana@university.edu",
                "phone": "0901234567",
                "academic_title": "TS",
            },
        }
    )

    faculty_id: int | None = None
    full_name: str = Field(min_length=1, max_length=200)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=50)
    academic_title: str | None = Field(default=None, max_length=100)


class SupervisorUpdate(BaseModel):
    faculty_id: int | None = None
    full_name: str | None = Field(default=None, min_length=1, max_length=200)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=50)
    academic_title: str | None = Field(default=None, max_length=100)


class SupervisorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    faculty_id: int | None
    full_name: str
    email: EmailStr | None = None
    phone: str | None = None
    academic_title: str | None = None
    created_at: datetime.datetime
