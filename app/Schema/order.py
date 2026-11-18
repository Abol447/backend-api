from datetime import datetime
from pydantic import BaseModel, ConfigDict

from app.models.Order import OrderStatus


class OrderBase(BaseModel):
    total_amount: int


class OrderCreate(OrderBase):
    user_id: int


class OrderResponse(OrderBase):
    id: int
    user_id: int
    status: OrderStatus
    created_at: datetime
    paid_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
