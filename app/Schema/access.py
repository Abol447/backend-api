from datetime import datetime
from enum import Enum

from app.Schema.user import UserOut
from pydantic import BaseModel, ConfigDict


class AccessType(str, Enum):
    PURCHASE = "purchase"
    GIFT = "gift"
    MANUAL = "manual"


class CourseAccessCreate(BaseModel):
    user_id: int
    course_id: int
    access_type: AccessType = AccessType.PURCHASE


class CourseAccessUpdate(BaseModel):
    access_type: AccessType | None = None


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
