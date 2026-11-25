from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict

from app.Schema.order_item import OrderItemResponse
from app.models.Order import OrderStatus


class OrderBase(BaseModel):
    total_amount: Decimal


class OrderCreate(OrderBase):
    user_id: int


class OrderResponse(OrderBase):
    id: int
    user_id: int
    status: OrderStatus
    created_at: datetime
    paid_at: datetime | None = None
    coupon_id: int | None = None
    coupon_code: str | None = None
    coupon_discount_amount: Decimal = Decimal("0.00")
    items: list[OrderItemResponse]

    model_config = ConfigDict(from_attributes=True)
