from pydantic import BaseModel, ConfigDict
from datetime import date
from app.Schema.user import UserOut


class TeacherCreate(BaseModel):
    user_id: int
    national_code: str


class TeacherUpdate(BaseModel):

    national_code: str | None = None
    bio: str | None = None
    education: str | None = None


class TeacherOut(BaseModel):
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
