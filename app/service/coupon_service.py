from sqlalchemy.orm import Session

from app.models.discount import Discount
from app.models.coupon import Coupon

from app.repositories.base import CRUDBase

from app.Schema.discount import DiscountCreate, DiscountUpdate
from app.Schema.coupon import (
    CouponCreate,
    CouponUpdate,
    CouponOut,
    CouponBase,
)

from app.exceptions import (
    InternalServerException,
    NotFoundException,
)


class CouponService:

    def __init__(
        self,
        discount_repo: CRUDBase[Discount, DiscountCreate, DiscountUpdate],
        coupon_repo: CRUDBase[Coupon, CouponCreate, CouponUpdate],
    ):
        self.discount_repo = discount_repo
        self.coupon_repo = coupon_repo

    def create(self, db: Session, coupon_data: CouponBase) -> CouponOut:
        try:
            discount = self.discount_repo.create(
                db,
                DiscountCreate(
                    percent=coupon_data.percent,
                    expire_at=coupon_data.expire_at,
                ),
            )

            return self.coupon_repo.create(
                db,
                CouponCreate(
                    code=coupon_data.code,
                    discount_id=discount.id,
                    max_usage=coupon_data.max_usage,
                    user_id=coupon_data.user_id,
                ),
            )

        except Exception as e:
            print(e)
            raise InternalServerException("cant create coupon")

    def get_all(self, db: Session):
        return self.coupon_repo.get_all(db)

    def get_by_id(self, db: Session, coupon_id: int):
        coupon = self.coupon_repo.get_by_id(db, coupon_id)

        if not coupon:
            raise NotFoundException("coupon not found")

        return coupon

    def update(
        self,
        db: Session,
        coupon_id: int,
        coupon_data: CouponUpdate,
    ):
        coupon = self.coupon_repo.get_by_id(db, coupon_id)

        if not coupon:
            raise NotFoundException("coupon not found")

        if coupon.discount_id:

            self.discount_repo.update(
                db,
                coupon.discount_id,
                DiscountUpdate(
                    percent=coupon_data.percent,
                    expire_at=coupon_data.expire_at,
                ),
            )

        return self.coupon_repo.update(
            db,
            coupon_id,
            CouponCreate(
                code=coupon_data.code,
                discount_id=coupon.discount_id,
                max_usage=coupon_data.max_usage,
                user_id=coupon_data.user_id,
            ),
        )

    def delete(self, db: Session, coupon_id: int):
        coupon = self.coupon_repo.get_by_id(db, coupon_id)

        if not coupon:
            raise NotFoundException("coupon not found")

        if coupon.discount_id:
            self.discount_repo.delete(db, coupon.discount_id)

        self.coupon_repo.delete(db, coupon_id)

        return {"message": "coupon deleted successfully"}