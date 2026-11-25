
from pydantic import BaseModel
from decimal import Decimal
from datetime import datetime
from typing import Optional

from enum import Enum


class PaymentStatus(str, Enum):
    PENDING = "pending"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELED = "canceled"

class PaymentMethod(str, Enum):
    ZARINPAL = "zarinpal"
    STRIPE = "stripe"




class PaymentCreate(BaseModel):
    cart_id: Optional[int] = None
    order_id: Optional[int] = None
    user_id : int
    coupon_id: Optional[int] = None
    original_amount: Decimal
    discount_amount: Decimal = Decimal("0")
    amount: Decimal
    payment_method: Optional[str] = None

class PaymentRequest(BaseModel):
    order_id: int

class PaymentUpdate(BaseModel):
    status: Optional[PaymentStatus] = None
    transaction_id: Optional[str] = None
    payment_method: Optional[str] = None


class PaymentOut(BaseModel):
    id: int
    user_id: int
    cart_id: Optional[int] = None
    order_id: Optional[int] = None
    coupon_id: Optional[int] = None
    original_amount: Decimal
    discount_amount: Decimal
    amount: Decimal
    status: PaymentStatus
    transaction_id: Optional[str] = None
    payment_method: Optional[str] = None
    created_at: datetime
    class Config:
        from_attributes = True
