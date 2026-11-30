from datetime import datetime
from app.Schema.user import UserOut
from app.models.course_access import AccessType
from pydantic import BaseModel, ConfigDict, field_validator


def normalize_access_type(value):
    return AccessType.ADMIN if value == "manual" else value


class CourseAccessCreate(BaseModel):
    user_id: int
    course_id: int
    access_type: AccessType = AccessType.PURCHASE

    @field_validator("access_type", mode="before")
    @classmethod
    def accept_legacy_manual_type(cls, value):
        return normalize_access_type(value)


class CourseAccessUpdate(BaseModel):
    access_type: AccessType | None = None

    @field_validator("access_type", mode="before")
    @classmethod
    def accept_legacy_manual_type(cls, value):
        return normalize_access_type(value)


class courseAccessCount(BaseModel):
    user_id: int


class CourseAccessResponse(BaseModel):
    id: int
    user_id: int
    course_id: int
    access_type: AccessType
    created_at: datetime
    user: UserOut

    class Config:
        from_attributes = True


class FreeAccessResponse(BaseModel):
    id: int
    user_id: int
    course_id: int
    access_type: AccessType
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TeacherStudentAccessResponse(BaseModel):
    id: int
    user_id: int
    course_id: int
    course_title: str
    name: str | None = None
    last_name: str | None = None
    birthday: datetime | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
