from pydantic import BaseModel, ConfigDict


class OrderItemBase(BaseModel):
    course_id: int
    price: int
    discount_amount: int = 0
    final_price: int


class OrderItemCreate(OrderItemBase):
    order_id: int


class OrderItemResponse(OrderItemBase):
    id: int
    order_id: int

    model_config = ConfigDict(from_attributes=True)
