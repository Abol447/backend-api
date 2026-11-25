from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.Order import Order, OrderStatus
from app.models.order_item import OrderItem
from app.repositories.CouponUsage_repository import CouponUsageRepository

from app.models.discount import Discount
from app.models.coupon import Coupon

from app.repositories.base import CRUDBase

from app.Schema.discount import DiscountCreate, DiscountUpdate
from app.Schema.coupon import (
    CouponCreate,
    CouponUpdate,
    CouponOut,
    CouponBase,
    CouponApplicationResponse,
)

from app.exceptions import (
    InternalServerException,
    BadRequestException,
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

    def apply_to_order(
        self, db: Session, order_id: int, user_id: int, code: str
    ) -> CouponApplicationResponse:
        try:
            order = db.scalar(
                select(Order)
                .where(Order.id == order_id, Order.user_id == user_id)
                .with_for_update()
            )
            if order is None:
                raise NotFoundException("Order")
            if order.status != OrderStatus.PENDING:
                raise BadRequestException("Order is not pending")

            coupon, discount = CouponUsageRepository().validate_coupon(
                db, code, user_id
            )
            subtotal = db.scalar(
                select(func.sum(OrderItem.final_price)).where(
                    OrderItem.order_id == order.id
                )
            )
            if subtotal is None:
                raise BadRequestException("Order has no items")

            amount = (subtotal * discount.percent / 100).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )
            order.coupon_id = coupon.id
            order.coupon_discount_amount = amount
            order.total_amount = subtotal - amount

            response = CouponApplicationResponse(
                order_id=order.id,
                coupon_id=coupon.id,
                coupon_discount_amount=amount,
                total_amount=order.total_amount,
            )
            db.commit()
            return response
        except HTTPException:
            db.rollback()
            raise
        except Exception as exc:
            db.rollback()
            logger.exception("Failed to apply coupon to order %s", order_id)
            raise InternalServerException("Failed to apply coupon") from exc

    def create(self, db: Session, coupon_data: CouponBase) -> CouponOut:
        try:
            created_at = datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)
            discount = self.discount_repo.create(
                db,
                DiscountCreate(
                    percent=coupon_data.percent,
                    expire_at=created_at + timedelta(days=7),
                ),
                auto_commit=False,
            )

            coupon = self.coupon_repo.create(
                db,
                CouponCreate(
                    code=coupon_data.code,
                    discount_id=discount.id,
                    max_usage=coupon_data.max_usage,
                    user_id=coupon_data.user_id,
                ),
                auto_commit=False,
            )
            coupon.created_at = created_at
            db.commit()
            logger.info("coupon created id=%s", coupon.id)
            return coupon

        except HTTPException:
            db.rollback()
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
        try:
            coupon = self.coupon_repo.get(db, coupon_id)

            if not coupon:
                raise NotFoundException("Coupon")

            return coupon
        except HTTPException:
            raise
        except Exception:
            logger.exception("failed to get coupon id=%s", coupon_id)
            raise InternalServerException(message="failed to get coupon")

    def update(self, db: Session, coupon_id: int, coupon_data: CouponUpdate):
        try:
            coupon = self.get_by_id(db, coupon_id)
            discount = coupon.discount
            if discount is None:
                raise NotFoundException("Discount")

            if coupon_data.percent is not None:
                discount.percent = coupon_data.percent
            if coupon_data.expire_at is not None:
                expire_at = coupon_data.expire_at
                if expire_at.tzinfo is not None:
                    expire_at = expire_at.astimezone(timezone.utc).replace(tzinfo=None)
                discount.expire_at = expire_at
            if coupon_data.code is not None:
                coupon.code = coupon_data.code
            if coupon_data.max_usage is not None:
                coupon.max_usage = coupon_data.max_usage
            if "user_id" in coupon_data.model_fields_set:
                coupon.user_id = coupon_data.user_id

            db.flush()
            response = CouponOut.model_validate(coupon)
            db.commit()
            return response
        except HTTPException:
            db.rollback()
            raise
        except Exception as exc:
            db.rollback()
            logger.exception("Failed to update coupon %s", coupon_id)
            raise InternalServerException("Failed to update coupon") from exc

    def delete(self, db: Session, coupon_id: int):
        # [Cline] Changed: wrapped in try/except with logging (was unprotected).
        try:
            coupon = self.coupon_repo.get(db, coupon_id)

            if not coupon:
                raise NotFoundException("Coupon")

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
