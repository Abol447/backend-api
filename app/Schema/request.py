from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

from app.models.TeacherRequest import RequestType, RequestStatus
from app.Schema.course import CourseResponse


class TeacherRequestCreate(BaseModel):
    course_id: int | None = None
    request_type: RequestType
    teacher_id: int | None = None
    request_message: str | None = Field(default=None, max_length=2000)


class TeacherRequestReview(BaseModel):
    id: int
    status: RequestStatus
    admin_message: str | None = Field(default=None, max_length=2000)


class TeacherRequestUpdate(BaseModel):
    course_id: int | None = None
    request_type: RequestType | None
    request_message: str | None = Field(default=None, max_length=2000)


class TeacherRequestResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    teacher_id: int
    course_id: int | None
    request_type: RequestType
    request_message: str | None
    status: RequestStatus
    created_at: datetime
    reviewed_at: datetime | None
    reviewed_by: int | None
    admin_message: str | None


class CoursePublicationRequestResponse(TeacherRequestResponse):
    course: CourseResponse | None
