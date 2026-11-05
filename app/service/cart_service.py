from decimal import Decimal

from app.models.cart import Cart
from app.repositories.base import CRUDBase
from app.Schema.cart import CartCreate, CartUpdate, CartCourseResponse, CartUser
from sqlalchemy.orm import Session
from app.exceptions import InternalServerException, NotFoundException
from fastapi import HTTPException
from app.repositories.CartRepository import CartRepository
from app.repositories.CouponUsage_repository import CouponUsageRepository
from app.Schema.course import CourseResponse
import logging
# [Cline] Added: logging import for service-level logging.

logger = logging.getLogger(__name__)
# [Cline] Added: module-level logger.


class cart_service:
    def __init__(self, cart_repo: CartRepository, coupon_repo: CouponUsageRepository ):
        self.cart_repo = cart_repo
        self.coupon_repo = coupon_repo
       

    def create_cart(self, db: Session, cart_data: CartCreate):
        try:
            cart = self.cart_repo.create(db, cart_data)
            logger.info("cart created id=%s", cart.id)
            return cart
        except HTTPException:
            # [Cline] Added: re-raise known HTTP errors untouched.
            raise
        except Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception and added rollback.
            db.rollback()
            logger.exception("failed to create cart")
            raise InternalServerException(message="failed to create cart")

    def get_cart(self, db: Session, cart_id: int):
        try:
            cart = self.cart_repo.get(db, cart_id)
            if not cart:
                raise NotFoundException(entity="cart")
            # [Cline] Note: pre-existing missing 'return cart' left unchanged (out of scope; flagged in review).
        except HTTPException:
            raise
        except Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception.
            logger.exception("failed to get cart")
            raise InternalServerException(message="failed to get cart")

    def get_carts(self, db: Session):
        try:
            carts = self.cart_repo.get_all(db)
            if not carts:
                raise NotFoundException(entity="carts")
            # [Cline] Note: pre-existing missing 'return carts' left unchanged (out of scope; flagged in review).
        except HTTPException:
            raise
        except Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception.
            logger.exception("failed to get carts")
            raise InternalServerException(message="failed to get carts")

    def update_cart(self, db: Session, cart_id: int, cart_data: CartUpdate):
        try:
            cart = self.get_cart(db, cart_id)
            result = self.cart_repo.update(db, cart, cart_data)
            logger.info("cart updated id=%s", cart_id)
            return result
        except HTTPException:
            raise
        except Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception and added rollback.
            db.rollback()
            logger.exception("failed to update cart")
            raise InternalServerException(message="failed to update cart")

    def delete_cart(self, db: Session, cart_id: int):
        try:
            cart = self.get_cart(db, cart_id)
            result = self.cart_repo.delete(db, cart)
            logger.info("cart deleted id=%s", cart_id)
            return result
        except HTTPException:
            raise
        except Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception and added rollback.
            db.rollback()
            logger.exception("failed to delete cart")
            raise InternalServerException(message="failed to delete cart")


    # def get_cart_user(self, db: Session, user_id: int):
    #     try:

    #         if not cart:
    #             return []

    #         return cart

    #     except Exception as e:
    #         raise InternalServerException(
    #             message="خطا در دریافت سبد خرید",
    #         ) from e
    def get_cart_user(self, db: Session, user_id: int):
        try:
            cart = self.cart_repo.get_user_cart(db, user_id)
            # [Cline] Changed: replaced print(cart) with logger.debug.
            logger.debug("get_cart_user cart=%s", cart)

            if not cart:
                return CartUser(
                    items=[],
                    price=Decimal("0"),
                    total_discount=Decimal("0"),
                    total_price=Decimal("0"),
                )

            result = []

            
            for cart_id, course_id, discount, course, cart_course_id in cart:
                result.append(
                    CartCourseResponse(
                        cart_id=cart_id,
                        course_id=course_id,
                        cart_course_id=cart_course_id,
                        discount=discount,
                        course=CourseResponse.model_validate(course),
                    )
                )

            price = Decimal("0")
            total_price = Decimal("0")
            total_discount = Decimal("0")
            for item in result:
                discount = item.discount or Decimal("0")
                price += item.course.price
                total_discount += item.course.price * discount / Decimal("100")
                total_price += item.course.price * (
                    Decimal("1") - discount / Decimal("100")
                )
            return CartUser(
                total_price=total_price,
                price=price,
                total_discount=total_discount,
                items=result,
            )
        except HTTPException:
            raise
        except Exception as e:
            # [Cline] Changed: replaced print(e)/print(type(e)) with logger.exception and added rollback.
            db.rollback()
            logger.exception("failed to get cart by user id")
            raise InternalServerException(message="failed to get cart by user id")

    def get_cart_by_user_id(self, db: Session, user_id: int):
        try:
            cart = self.cart_repo.filter_by(db, user_id=user_id)
            if  cart is None:
                cart = self.create_cart(db, CartCreate(user_id=user_id))
            return cart[0]
        except HTTPException:
            raise
        except Exception as e:
            # [Cline] Changed: replaced print(e)/print(type(e)) with logger.exception and added rollback.
            db.rollback()
            logger.exception("failed to get cart by user id")
            raise InternalServerException(message="failed to get cart by user id")
