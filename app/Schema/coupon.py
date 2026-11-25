from pydantic import BaseModel, Field, StringConstraints
from typing import Annotated, Optional
from datetime import datetime
from decimal import Decimal
from app.Schema.discount import discount_coupon_out


class CouponBase(BaseModel):

    code: Optional[str] = None

    user_id: Optional[int] = None

    max_usage: int = 1

    percent: Decimal | None = Field(default=None, gt=0, le=100)

    expire_at: datetime | None = None


class CouponCreate(BaseModel):
    code: Optional[str] = None

    discount_id: int

    user_id: Optional[int] = None

    max_usage: int = 1


class CouponUpdate(BaseModel):

    code: Optional[str] = None

    user_id: Optional[int] = None

    max_usage: Optional[int] = None

    percent: Decimal | None = Field(default=None, gt=0, le=100)

    expire_at: datetime | None = None


class CouponOut(BaseModel):

    id: int
    user_id: Optional[int] = None
    max_usage: int = 1
    used_count: int
    created_at: datetime
    discount: discount_coupon_out

    class Config:
        from_attributes = True


class CouponApply(BaseModel):
    code: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)
    ]


class CouponApplicationResponse(BaseModel):
    order_id: int
    coupon_id: int
    coupon_discount_amount: Decimal
    total_amount: Decimal
