from pydantic import BaseModel
from typing import Optional
from fastapi import Form
from decimal import Decimal
from app.models.course import CourseLevel , CourseStatus
from app.Schema.teacher import TeacherOut
from app.Schema.access import courseAccessCount
from app.Schema.review import courseRating
class CourseCreate(BaseModel):
    title: str
    description: Optional[str] = None
    teacher_id: int
    category_id: Optional[int] = None
    course_level: str
    banner : Optional[str] = None
    trailer_url : Optional[str] = None
    prerequisites: Optional[str] = None
    price: Decimal = Decimal("0")
    is_free: bool = False
    course_hour: int = 0

    @classmethod
    def as_form(
        cls,
        title: str = Form(...),
        description: str = Form(None),
        teacher_id: int = Form(...),
        category_id: int = Form(None),
        course_level: str = Form(...),
        trailer_url : str = Form(None),
        banner : str = Form(None),
        prerequisites: str = Form(None),
        price: Decimal = Form(0),
        is_free: bool = Form(False),
        course_hour: int = Form(0),
    ):
        return cls(
            title=title,
            description=description,
            trailer_url =trailer_url , 
            banner = banner,
            teacher_id=teacher_id,
            category_id=category_id,
            course_level=course_level,
            prerequisites=prerequisites,
            price=price,
            is_free=is_free,
            course_hour=course_hour,
        )

class CourseUpdate(BaseModel):

    title: str | None = None
    description: str | None = None

    category_id: int | None = None
    course_level: CourseLevel | None = None

    prerequisites: str | None = None
    banner : Optional[str] = None
    trailer_url : Optional[str] = None
    price: Decimal | None = None

    is_free: bool | None = None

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
        course_hour: int | None = Form(None),

        status: CourseStatus | None = Form(None),
    ):
        return cls(
            title=title,
            description=description,
            category_id=category_id,
            course_level=course_level,
            prerequisites=prerequisites,
            price=price,
            is_free=is_free,
            course_hour=course_hour,
            status=status,
        )




class CourseResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    teacher_id: int
    category_id: Optional[int]
    course_level: CourseLevel
    prerequisites: Optional[str]
    price: Decimal
    banner: Optional[str]
    trailer_url: Optional[str]
    is_free: bool
    status: CourseStatus
    course_hour: int
    class Config:
        from_attributes = True




   