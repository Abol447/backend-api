from datetime import datetime
from pydantic import BaseModel


class CouponUsageBase(BaseModel):
    coupon_id: int
    user_id: int


class CouponUsageCreate(CouponUsageBase):
    pass


class CouponUsageUpdate(BaseModel):
    pass


class CouponUsageOut(CouponUsageBase):
    id: int
    used_at: datetime

    class Config:
        from_attributes = True