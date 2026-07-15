from datetime import datetime
from enum import Enum

from pydantic import BaseModel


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


class courseAccessCount(BaseModel) : 
    user_id: int

class CourseAccessResponse(BaseModel):
    id: int
    user_id: int
    course_id: int
    access_type: AccessType
    created_at: datetime

    class Config:
        from_attributes = True