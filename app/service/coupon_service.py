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
import logging
# [Cline] Added: logging import.
from fastapi import HTTPException
# [Cline] Added: HTTPException import for re-raising known HTTP errors.

logger = logging.getLogger(__name__)
# [Cline] Added: module-level logger.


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

            coupon = self.coupon_repo.create(
                db,
                CouponCreate(
                    code=coupon_data.code,
                    discount_id=discount.id,
                    max_usage=coupon_data.max_usage,
                    user_id=coupon_data.user_id,
                ),
            )
            logger.info("coupon created id=%s", coupon.id)
            return coupon

        except HTTPException:
            raise
        except Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception and added rollback.
            db.rollback()
            logger.exception("failed to create coupon")
            raise InternalServerException("cant create coupon")

    def get_all(self, db: Session):
        # [Cline] Changed: wrapped in try/except with logging (was unprotected).
        try:
            return self.coupon_repo.get_all(db)
        except HTTPException:
            raise
        except Exception:
            logger.exception("failed to get coupons")
            raise InternalServerException(message="failed to get coupons")

    def get_by_id(self, db: Session, coupon_id: int):
        # [Cline] Changed: wrapped in try/except with logging (was unprotected).
        # [Cline] Note: pre-existing coupon_repo.get_by_id() (not on CRUDBase) left unchanged (out of scope).
        try:
            coupon = self.coupon_repo.get_by_id(db, coupon_id)

            if not coupon:
                raise NotFoundException("coupon not found")

            return coupon
        except HTTPException:
            raise
        except Exception:
            logger.exception("failed to get coupon id=%s", coupon_id)
            raise InternalServerException(message="failed to get coupon")

    def update(
        self,
        db: Session,
        coupon_id: int,
        coupon_data: CouponUpdate,
    ):
        # [Cline] Changed: wrapped in try/except with logging (was unprotected).
        try:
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

            updated = self.coupon_repo.update(
                db,
                coupon_id,
                CouponCreate(
                    code=coupon_data.code,
                    discount_id=coupon.discount_id,
                    max_usage=coupon_data.max_usage,
                    user_id=coupon_data.user_id,
                ),
            )
            logger.info("coupon updated id=%s", coupon_id)
            return updated

        except HTTPException:
            raise
        except Exception:
            db.rollback()
            logger.exception("failed to update coupon id=%s", coupon_id)
            raise InternalServerException(message="failed to update coupon")

    def delete(self, db: Session, coupon_id: int):
        # [Cline] Changed: wrapped in try/except with logging (was unprotected).
        try:
            coupon = self.coupon_repo.get_by_id(db, coupon_id)

            if not coupon:
                raise NotFoundException("coupon not found")

            if coupon.discount_id:
                self.discount_repo.delete(db, coupon.discount_id)

            self.coupon_repo.delete(db, coupon_id)

            logger.info("coupon deleted id=%s", coupon_id)
            return {"message": "coupon deleted successfully"}

        except HTTPException:
            raise
        except Exception:
            db.rollback()
            logger.exception("failed to delete coupon id=%s", coupon_id)
            raise InternalServerException(message="failed to delete coupon")