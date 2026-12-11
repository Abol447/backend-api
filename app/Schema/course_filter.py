from decimal import Decimal
from typing import Optional
from app.Schema.common.pagination import PaginationParams
from pydantic import BaseModel
from datetime import datetime

# from app.models.course import CourseLevel
from enum import Enum


class CourseSort(str, Enum):
    newest = "newest"
    oldest = "oldest"
    price_low = "price_low"
    price_high = "price_high"
    popular = "popular"


class CourseLevelEnum(str, Enum):
    beginner = "beginner"
    intermediate = "intermediate"
    advanced = "advanced"


class CourseFilter(PaginationParams):

    search: Optional[str] = None

    teacher_id: Optional[int] = None

    category_id: Optional[int] = None

    user_id: Optional[int] = None

    level: Optional[CourseLevelEnum] = None

    is_free: Optional[bool] = None

    min_price: Optional[float] = None

    max_price: Optional[float] = None

    sort: Optional[CourseSort] = None


class CourseListResponse(BaseModel):
    id: int
    title: str
    expire_time: Optional[datetime] = None
    course_level: str
    course_hour: int
    banner: str | None = None
    teacher_name: str
    rating: float
    review_count: int
    students: int
    slug: str | None = None
    price: Decimal
    discount: Optional[Decimal] = None
