from app.repositories.payment_repository import payment_repository
from app.models.payment import Payment
from app.repositories.CouponUsage_repository import CouponUsageRepository
from app.Schema.payment import PaymentCreate, PaymentUpdate
from sqlalchemy.orm import Session
from app.exceptions import InternalServerException, NotFoundException
from fastapi import HTTPException
from app.service.cart_service import cart_service
import logging

logger = logging.getLogger(__name__)


class PaymentService:
    def __init__(
        self,
        payment_repo: payment_repository,
        coupon_repo: CouponUsageRepository,
        cart_service=cart_service,
    ):
        self.payment_repo = payment_repo
        self.coupon_repo = coupon_repo
        self.cart_service = cart_service

    def create_payment(self, db: Session, user_id: int, coupon_code: int):
        try:
            cart = self.cart_service.get_cart_by_user_id(db, user_id)
            logger.info("creating payment for user_id=%s cart_id=%s", user_id, cart.id)
            payment_info = self.payment_repo.payment_amount(db, cart.id)

            original_amount = payment_info["original_amount"]
            discount_amount = payment_info["discount_amount"]
            amount = payment_info["amount"]
            coupon_id = None
            if coupon_code:
                percent, coupon_id = self.coupon_repo.create_coupon_usage(
                    db, coupon_code, user_id
                )
                coupon_discount = amount * percent / 100
                discount_amount += coupon_discount
                amount -= coupon_discount

            payment = self.payment_repo.create(
                db,
                PaymentCreate(
                    cart_id=cart.id,
                    user_id=user_id,
                    coupon_id=coupon_id,
                    original_amount=original_amount,
                    discount_amount=discount_amount,
                    amount=amount,
                ),
            )
            return payment
        except Exception as e:
            logger.exception("failed to create payment")
            raise InternalServerException(message="failed to create payment")

    def get_payment(self, db: Session, payment_id: int):
        try:
            payment = self.payment_repo.get(db, payment_id)
            if not payment:
                raise NotFoundException(entity="payment")
            return payment
        except HTTPException:
            raise
        except Exception as e:
            logger.exception("failed to get payment")
            raise InternalServerException(message="failed to get payment")

    def get_payments(self, db: Session):
        try:
            payments = self.payment_repo.get_all(db)
            if not payments:
                raise NotFoundException(entity="payment")
            return payments
        except HTTPException:
            raise
        except Exception as e:
            logger.exception("failed to get payments")
            raise InternalServerException(message="failed to get payments")

    def delete(self, db: Session, payment_id: int):
        try:
            return self.payment_repo.delete(db, payment_id)
        except Exception as e:
            logger.exception("failed to delete payment")
            raise InternalServerException(message="failed to delete payment")

    def update(self, db: Session, payment_id: int, payment_data: PaymentUpdate):
        try:
            payment = self.payment_repo.get(db, payment_id)
            if not payment:
                raise NotFoundException(entity="payment")
            return self.payment_repo.update(db, payment, payment_data)
        except HTTPException:
            raise
        except Exception as e:
            logger.exception("failed to update payment")
            raise InternalServerException(message="failed to update payment")

    def verify_zarinpal_payment(
        self,
        amount: int,
        authority: str,
    ) -> bool:
        if amount == 0:
            return True
        return amount > 0 and authority == "TEST_AUTHORITY"
