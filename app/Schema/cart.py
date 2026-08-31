from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from app.Schema.course import CourseResponse


class CartCreate(BaseModel):
    user_id: int


class CartUpdate(BaseModel):
    user_id: int | None = None

class CartCourseResponse(BaseModel):
    cart_id: int
    cart_course_id : int
    course_id: int
    discount: Decimal | None
    course: CourseResponse

    model_config = ConfigDict(from_attributes=True)


class CartUser(BaseModel):
    total_price: Decimal = 0
    price: Decimal = 0
    total_discount: Decimal = 0
    items: list[CartCourseResponse] = []
class CartResponse(BaseModel):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)