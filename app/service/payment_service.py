import logging
from datetime import datetime
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.Schema.payment import PaymentCreate, PaymentStatus, PaymentUpdate
from app.exceptions import InternalServerException, NotFoundException
from app.models.Order import Order, OrderStatus
from app.models.course_access import AccessType, CourseAccess
from app.models.coupon_usage import CouponUsage
from app.models.payment import Payment
from app.repositories.payment_repository import payment_repository
from app.service.teacher_transaction_service import TeacherTransactionService
from app.models.teacher_transaction import TeacherTransaction
from app.repositories.base import CRUDBase

logger = logging.getLogger(__name__)


class PaymentService:
    def __init__(self, payment_repo: payment_repository, transaction_service: TeacherTransactionService | None = None):
        self.payment_repo = payment_repo
        self.transaction_service = transaction_service or TeacherTransactionService(CRUDBase(TeacherTransaction))

    def create_payment(self, db: Session, user_id: int, order_id: int):
        try:
            order = db.scalar(
                select(Order)
                .options(selectinload(Order.items))
                .where(Order.id == order_id, Order.user_id == user_id)
                .with_for_update()
            )
            if order is None:
                raise NotFoundException(entity="order")
            if order.status != OrderStatus.PENDING:
                raise HTTPException(status_code=409, detail="Order is not pending")
            if not order.items:
                raise HTTPException(status_code=400, detail="Order has no items")

            pending = db.scalar(
                select(Payment)
                .where(Payment.order_id == order_id, Payment.status == PaymentStatus.PENDING)
                .order_by(Payment.id.desc())
            )
            if pending is not None:
                if pending.amount != order.total_amount or pending.coupon_id != order.coupon_id:
                    pending.status = PaymentStatus.CANCELED
                else:
                    db.commit()
                    return pending

            original_amount = sum((item.price for item in order.items), Decimal("0"))
            payment = self.payment_repo.create(
                db,
                PaymentCreate(
                    order_id=order.id,
                    user_id=user_id,
                    coupon_id=order.coupon_id,
                    original_amount=original_amount,
                    discount_amount=original_amount - order.total_amount,
                    amount=order.total_amount,
                ),
                auto_commit=False,
            )
            db.commit()
            db.refresh(payment)
            return payment
        except HTTPException:
            db.rollback()
            raise
        except Exception as exc:
            db.rollback()
            logger.exception("Failed to create payment for order %s", order_id)
            raise InternalServerException(message="Failed to create payment") from exc

    def get_payment(self, db: Session, payment_id: int, user_id: int):
        payment = self.payment_repo.get(db, payment_id)
        if payment is None or payment.user_id != int(user_id):
            raise NotFoundException(entity="payment")
        return payment

    def get_payments(self, db: Session, user_id: int):
        return self.payment_repo.filter_by(db, user_id=int(user_id))

    def delete(self, db: Session, payment_id: int):
        payment = self.payment_repo.get(db, payment_id)
        if payment is None:
            raise NotFoundException(entity="payment")
        if payment.status != PaymentStatus.PENDING:
            raise HTTPException(status_code=409, detail="Only pending payments can be deleted")
        return self.payment_repo.delete(db, payment_id)

    def update(self, db: Session, payment_id: int, payment_data: PaymentUpdate):
        try:
            payment = db.scalar(select(Payment).where(Payment.id == payment_id).with_for_update())
            if payment is None:
                raise NotFoundException(entity="payment")
            if payment.status != PaymentStatus.PENDING:
                raise HTTPException(status_code=409, detail="Payment is already finalized")

            order = None
            if payment.order_id is not None:
                order = db.scalar(
                    select(Order)
                    .options(selectinload(Order.items))
                    .where(Order.id == payment.order_id)
                    .with_for_update()
                )
                if order is None or order.status != OrderStatus.PENDING:
                    raise HTTPException(status_code=409, detail="Order is not pending")

            changes = payment_data.model_dump(exclude_unset=True, exclude_none=True)
            for field, value in changes.items():
                setattr(payment, field, value)

            if order is not None and payment.status == PaymentStatus.SUCCESS:
                if not payment.transaction_id:
                    raise HTTPException(status_code=400, detail="Transaction ID is required")
                if payment.amount != order.total_amount or payment.coupon_id != order.coupon_id:
                    raise HTTPException(status_code=409, detail="Payment does not match order")
                paid_at = datetime.utcnow()
                self.transaction_service.record_payment(db, order, payment, paid_at)
                if order.coupon_id is not None:
                    usage = db.scalar(
                        select(CouponUsage).where(
                            CouponUsage.coupon_id == order.coupon_id,
                            CouponUsage.user_id == order.user_id,
                        )
                    )
                    if usage is not None:
                        raise HTTPException(status_code=409, detail="Coupon was already used")
                    db.add(CouponUsage(coupon_id=order.coupon_id, user_id=order.user_id))
                for item in order.items:
                    access = db.scalar(
                        select(CourseAccess).where(
                            CourseAccess.user_id == order.user_id,
                            CourseAccess.course_id == item.course_id,
                        )
                    )
                    if access is None:
                        db.add(CourseAccess(
                            user_id=order.user_id,
                            course_id=item.course_id,
                            access_type=AccessType.PURCHASE,
                        ))
                order.status = OrderStatus.PAID
                order.paid_at = paid_at
                order.transaction_code = payment.transaction_id
            elif order is not None and payment.status == PaymentStatus.FAILED:
                order.status = OrderStatus.FAILED

            db.commit()
            db.refresh(payment)
            return payment
        except HTTPException:
            db.rollback()
            raise
        except Exception as exc:
            db.rollback()
            logger.exception("Failed to update payment %s", payment_id)
            raise InternalServerException(message="Failed to update payment") from exc
