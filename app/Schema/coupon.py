from pydantic import BaseModel , Field
from typing import Optional
from datetime import datetime
from decimal import Decimal
from app.Schema.discount import  discount_coupon_out

class CouponBase(BaseModel):

    code: Optional[str] = None


    user_id: Optional[int] = None

    max_usage: int = 1

    percent: Decimal | None = Field(
        default=None,
        gt=0,
        le=100
    )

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

    expire_at: Optional[datetime] = None

    percent: Decimal | None = Field(
        default=None,
        gt=0,
        le=100
    )

    expire_at: datetime | None = None



class CouponOut(BaseModel):

    id: int
    user_id: Optional[int] = None
    max_usage: int = 1
    used_count: int
    created_at: datetime
    discount : discount_coupon_out

    class Config:
        from_attributes = True