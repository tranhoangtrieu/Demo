from __future__ import annotations

import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class StudentCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "student_code": "SV001",
                "full_name": "Tran Thi B",
                "email": "tranthib@student.edu",
                "phone": "0912345678",
                "class_name": "DI21",
                "enrollment_year": 2024,
                "major_id": 1,
            },
        }
    )

    student_code: Optional[str] = Field(default=None, max_length=50)
    full_name: str = Field(min_length=1, max_length=200)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(default=None, max_length=50)
    class_name: Optional[str] = Field(default=None, max_length=100)
    enrollment_year: Optional[int] = Field(default=None, ge=1990, le=2100)
    major_id: Optional[int] = None


class StudentUpdate(BaseModel):
    student_code: Optional[str] = Field(default=None, max_length=50)
    full_name: Optional[str] = Field(default=None, min_length=1, max_length=200)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(default=None, max_length=50)
    class_name: Optional[str] = Field(default=None, max_length=100)
    enrollment_year: Optional[int] = Field(default=None, ge=1990, le=2100)
    major_id: Optional[int] = None


class StudentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    student_code: Optional[str] = None
    full_name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    class_name: Optional[str] = None
    enrollment_year: Optional[int] = None
    major_id: Optional[int] = None
    created_at: datetime.datetime

