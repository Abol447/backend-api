from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict


class PaymentStatus(str, Enum):
    PENDING = "pending"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELED = "canceled"

class PaymentMethod(str, Enum):
    ZARINPAL = "zarinpal"
    STRIPE = "stripe"


class PaymentCreate(BaseModel):
    user_id: int
    cart_id: int
    amount: float
    payment_method: PaymentMethod | None = None


class PaymentUpdate(BaseModel):
    status: PaymentStatus | None = None
    transaction_id: str | None = None
    payment_method: str | None = None


class PaymentResponse(BaseModel):
    id: int
    user_id: int
    cart_id: int
    amount: float
    status: PaymentStatus
    transaction_id: str | None = None
    payment_method: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)