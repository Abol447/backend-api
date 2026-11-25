from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class OrderItemBase(BaseModel):
    course_id: int
    price: Decimal
    discount_amount: Decimal = Decimal("0")
    final_price: Decimal


class OrderItemCreate(OrderItemBase):
    order_id: int


class OrderItemCourse(BaseModel):
    title: str
    banner: str | None = None
    course_level: str
    course_hour: int | None = None

    model_config = ConfigDict(from_attributes=True)


class OrderItemResponse(OrderItemBase):
    course: OrderItemCourse | None = None
    course_title: str | None = None
    id: int
    order_id: int

    model_config = ConfigDict(from_attributes=True)
