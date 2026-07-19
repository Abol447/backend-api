from app.models.coupon_usage import CouponUsage 
from app.repositories.base import CRUDBase
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.models.coupon import Coupon
from app.models.discount import Discount
from app.models.coupon_usage import CouponUsage
from app.Schema.CouponUsage import CouponUsageCreate ,CouponUsageUpdate
from app.exceptions import BadRequestException
from datetime import datetime

class CouponUsageRepository (CRUDBase[CouponUsage , CouponUsageCreate , CouponUsageUpdate]):
    
    def __init__(self):
        super().__init__(CouponUsage)

    from datetime import datetime


    def create_coupon_usage(
        self,
        db: Session,
        coupon_code: str,
        user_id: int
    ):
        row = (
            db.query(
                Coupon,
                Discount,
                func.count(CouponUsage.id).label("total_usage")
            )
            .join(
                Discount,
                Discount.id == Coupon.discount_id
            )
            .outerjoin(
                CouponUsage,
                CouponUsage.coupon_id == Coupon.id
            )
            .filter(
                Coupon.code == coupon_code
            )
            .group_by(
                Coupon.id,
                Discount.id
            )
            .first()
        )

        if row is None:
            raise BadRequestException("Coupon not found")

        coupon, discount, total_usage = row

        if discount.expire_at < datetime.now():
            raise BadRequestException("Coupon expired")

        if coupon.user_id is not None and coupon.user_id != user_id:
            raise BadRequestException("This coupon is not for this user")

        if total_usage >= coupon.max_usage:
            raise BadRequestException("Coupon usage limit reached")

        used_before = (
            db.query(CouponUsage)
            .filter(
                CouponUsage.coupon_id == coupon.id,
                CouponUsage.user_id == user_id
            )
            .first()
        )

        if used_before:
            raise BadRequestException("You have already used this coupon")

        usage = CouponUsageCreate(
            coupon_id=coupon.id,
            user_id=user_id
        )

        self.create(db, usage)

        return {
            "percent": discount.percent,
            "coupon_id": coupon.id
        }
                