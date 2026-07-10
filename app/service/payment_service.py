from app.repositories.base import CRUDBase
from app.models.payment import Payment
from app.Schema.payment import PaymentCreate , PaymentUpdate
from sqlalchemy.orm import Session
from app.exceptions import InternalServerException , NotFoundException
from fastapi import HTTPException
from app.service.cart_service import cart_service
import logging

logger = logging.getLogger(__name__)

class PaymentService:
    def __init__(self, repo: CRUDBase[Payment, PaymentCreate, PaymentUpdate]):
        self.repo = repo

    def create_payment(self, db: Session , user_id : int , carts : cart_service ):
        try:
            cart = carts.get_cart_by_user_id(db , user_id)

            amount = sum(
                item.course.price
                for item in cart.cart_courses
            )
            return self.repo.create(db , PaymentCreate(
                user_id = user_id , 
                cart_id= cart.id ,
                amount= amount
            ))
        except Exception as e:
            logger.exception("failed to create payment")
            raise InternalServerException(message="failed to create payment")

    def get_payment(self, db: Session, payment_id: int):
        try:
            payment = self.repo.get(db, payment_id)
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
            payments = self.repo.get_all(db)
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
            return self.repo.delete(db, payment_id)
        except Exception as e:
            logger.exception("failed to delete payment")
            raise InternalServerException(message="failed to delete payment")

    def update(self, db: Session, payment_id: int, payment_data: PaymentUpdate):
        try:
            payment = self.repo.get(db, payment_id)
            if not payment:
                raise NotFoundException(entity="payment")
            return self.repo.update(db, payment, payment_data)
        except HTTPException:
            raise
        except Exception as e:
            logger.exception("failed to update payment")
            raise InternalServerException(message="failed to update payment")

            