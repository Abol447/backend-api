from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy import delete, select

from app.models.cart import Cart
from app.models.cart_course import CartCourse
from app.models.course import Course
from app.models.user import User
from app.Schema.cart import CartCreate, CartUpdate, CartCourseResponse, CartUser
from sqlalchemy.orm import Session
from app.exceptions import BadRequestException, InternalServerException, NotFoundException
from fastapi import HTTPException
from app.repositories.CartRepository import CartRepository
from app.repositories.CouponUsage_repository import CouponUsageRepository
from app.Schema.course import CourseResponse
import logging
# [Cline] Added: logging import for service-level logging.

logger = logging.getLogger(__name__)
# [Cline] Added: module-level logger.


def calculate_course_discount(price: Decimal, percent: Decimal | None) -> Decimal:
    return (price * (percent or Decimal("0")) / 100).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )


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
            return cart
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
            return carts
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
            self.get_cart(db, cart_id)
            result = self.cart_repo.delete(db, cart_id)
            logger.info("cart deleted id=%s", cart_id)
            return result
        except HTTPException:
            raise
        except Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception and added rollback.
            db.rollback()
            logger.exception("failed to delete cart")
            raise InternalServerException(message="failed to delete cart")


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
            total_discount = Decimal("0")
            for item in result:
                price += item.course.price
                total_discount += calculate_course_discount(item.course.price, item.discount)
            return CartUser(
                total_price=price - total_discount,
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
            carts = self.cart_repo.filter_by(db, user_id=user_id)
            if carts:
                return carts[0]
            cart = self._lock_user_cart(db, user_id)
            if cart is not None:
                db.commit()
                return cart
            return self.create_cart(db, CartCreate(user_id=user_id))
        except HTTPException:
            raise
        except Exception as e:
            # [Cline] Changed: replaced print(e)/print(type(e)) with logger.exception and added rollback.
            db.rollback()
            logger.exception("failed to get cart by user id")
            raise InternalServerException(message="failed to get cart by user id")


    def add_course(self, db: Session, user_id: int, course_id: int) -> CartCourse:
        try:
            cart = self._lock_user_cart(db, user_id)
            course = db.get(Course, course_id)
            if course is None:
                raise NotFoundException("Course")
            if course.is_free:
                raise BadRequestException("برای دوره رایگان از ثبت‌نام رایگان استفاده کنید")
            if cart is None:
                cart = self.cart_repo.create(db, CartCreate(user_id=user_id), auto_commit=False)

            existing = db.scalar(
                select(CartCourse).where(
                    CartCourse.cart_id == cart.id, CartCourse.course_id == course_id
                )
            )
            if existing is not None:
                raise BadRequestException("course is already in cart")

            item = CartCourse(cart_id=cart.id, course_id=course_id)
            db.add(item)
            db.commit()
            return item
        except HTTPException:
            db.rollback()
            raise
        except Exception as exc:
            db.rollback()
            logger.exception("Failed to add course to cart for user %s", user_id)
            raise InternalServerException("Failed to add course to cart") from exc

    def remove_item(self, db: Session, user_id: int, item_id: int) -> None:
        try:
            cart = self._lock_user_cart(db, user_id)
            item = db.get(CartCourse, item_id)
            if cart is None or item is None or item.cart_id != cart.id:
                raise NotFoundException("Cart item")
            db.delete(item)
            db.commit()
        except HTTPException:
            db.rollback()
            raise
        except Exception as exc:
            db.rollback()
            logger.exception("Failed to remove cart item %s", item_id)
            raise InternalServerException("Failed to remove cart item") from exc

    def clear_cart(self, db: Session, user_id: int) -> None:
        try:
            cart = self._lock_user_cart(db, user_id)
            if cart is not None:
                db.execute(delete(CartCourse).where(CartCourse.cart_id == cart.id))
            db.commit()
        except HTTPException:
            db.rollback()
            raise
        except Exception as exc:
            db.rollback()
            logger.exception("Failed to clear cart for user %s", user_id)
            raise InternalServerException("Failed to clear cart") from exc

    def _lock_user_cart(self, db: Session, user_id: int) -> Cart | None:
        user = db.scalar(select(User.id).where(User.id == user_id).with_for_update())
        if user is None:
            raise NotFoundException("User")
        return db.scalar(select(Cart).where(Cart.user_id == user_id).with_for_update())
