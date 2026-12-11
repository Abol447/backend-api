from pydantic import BaseModel, ConfigDict
from typing import Optional
from fastapi import Form
from datetime import datetime
from decimal import Decimal

from app.models.course import CourseLevel, CourseStatus
from app.Schema.teacher import TeacherOut, TeacherDetail
from app.Schema.review import CourseReviewResponse
from app.Schema.section import SectionForCourse
from app.Schema.course_file import CourseFileOut


class CourseCreate(BaseModel):
    title: str
    description: Optional[str] = None
    teacher_id: int | None = None
    category_id: int
    course_level: Optional[str] = None
    banner: Optional[str] = None
    trailer_url: Optional[str] = None
    prerequisites: Optional[str] = None
    expire_time: Optional[datetime] = None
    price: Decimal = Decimal("0")
    is_free: bool = False
    course_hour: int = 0

    @classmethod
    def as_form(
        cls,
        title: str = Form(...),
        description: str = Form(None),
        teacher_id: int = Form(None),
        category_id: int = Form(...),
        course_level: str = Form(None),
        trailer_url: str = Form(None),
        banner: str = Form(None),
        prerequisites: str = Form(None),
        price: Decimal = Form(0),
        is_free: bool = Form(False),
        expire_time: datetime = Form(None),
        course_hour: int = Form(0),
    ):
        return cls(
            title=title,
            description=description,
            trailer_url=trailer_url,
            banner=banner,
            teacher_id=teacher_id,
            category_id=category_id,
            course_level=course_level,
            prerequisites=prerequisites,
            price=price,
            is_free=is_free,
            expire_time=expire_time,
            course_hour=course_hour,
        )


class CourseUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    category_id: int | None = None
    course_level: CourseLevel | None = None
    prerequisites: str | None = None
    banner: Optional[str] = None
    trailer_url: Optional[str] = None
    price: Decimal | None = None
    slug: str | None = None
    is_free: bool | None = None
    expire_time: Optional[datetime] = None
    course_hour: int | None = None
    status: CourseStatus | None = None

    @classmethod
    def as_form(
        cls,
        title: str | None = Form(None),
        description: str | None = Form(None),
        category_id: int | None = Form(None),
        course_level: CourseLevel | None = Form(None),
        prerequisites: str | None = Form(None),
        price: Decimal | None = Form(None),
        is_free: bool | None = Form(None),
        slug: str | None = Form(None),
        expire_time: datetime | None = Form(None),
        course_hour: int | None = Form(None),
        status: CourseStatus | None = Form(None),
    ):
        return cls(
            title=title,
            description=description,
            category_id=category_id,
            course_level=course_level,
            prerequisites=prerequisites,
            slug=slug,
            price=price,
            is_free=is_free,
            expire_time=expire_time,
            course_hour=course_hour,
            status=status,
        )


class CourseResponse(BaseModel):
    id: int
    title: str
    expire_time: Optional[datetime]
    description: Optional[str]
    teacher_id: int
    category_id: Optional[int]
    course_level: CourseLevel
    prerequisites: Optional[str]
    price: Decimal
    slug: str | None = None
    banner: Optional[str]
    trailer_url: Optional[str]
    is_free: bool
    status: CourseStatus
    course_hour: int
    updated_at: datetime
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RatingItem(BaseModel):
    star: int
    count: int
    percent: int


class RatingSummary(BaseModel):
    average: float
    total: int
    rates: list[RatingItem]


class CourseDetailOut(BaseModel):
    course: CourseResponse
    teacher_firstname: str | None
    teacher_lastname: str | None
    rating: float
    students: int
    discount: int | None
    summary: RatingSummary
    review: list[CourseReviewResponse]
    files: list[CourseFileOut] | None
    teacher_detail: TeacherDetail
    section: list[SectionForCourse]

    model_config = ConfigDict(from_attributes=True)


class MyCourseResponse(BaseModel):
    course_hour: int = 0
    id: int
    category_id: Optional[int] = None
    price: Decimal = Decimal("0")
    is_free: bool = False
    banner: Optional[str] = None
    title: str
    slug: Optional[str] = None
    course_level: str
    teacher: TeacherOut

    model_config = ConfigDict(from_attributes=True)


class CoursePublished(BaseModel):
    course_id: int
    teacher_id: int


class Publish(BaseModel):
    status: CourseStatus = CourseStatus.published
