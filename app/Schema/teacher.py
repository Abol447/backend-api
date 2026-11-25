from decimal import Decimal
from datetime import date

from pydantic import BaseModel, ConfigDict 
from datetime import date
from app.Schema.user import UserOut
from typing import Optional
from datetime import datetime

class TeacherCreate(BaseModel):
    user_id: int
    national_code: str


class TeacherUpdate(BaseModel):

    national_code: str | None = None
    bio: str | None = None
    education: str | None = None

class TeacherUpdateIn(TeacherUpdate) : 
    phone_number : Optional[str] = None
    birthday : Optional[datetime] = None
    last_name : Optional[str] = None
    name : Optional[str] = None
class TeacherOut(BaseModel):
    is_verified: bool
    id: int
    user_id: int

    national_code: str | None = None
    bio: str | None = None
    education: str | None = None
    user: UserOut
    model_config = ConfigDict(from_attributes=True)


class TeacherDetail(BaseModel):
    teacher: TeacherOut
    rating: float
    course_count: int
    student_count: int


class teacher_register(TeacherCreate):
    email: str
    last_name: str
    first_name: str


class TeacherRevenuePoint(BaseModel):
    date: date
    revenue: Decimal


class TeacherRevenueResponse(BaseModel):
    total_revenue: Decimal
    points: list[TeacherRevenuePoint]
