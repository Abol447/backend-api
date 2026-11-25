from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.cart import Cart
from app.models.cart_course import CartCourse
from app.models.course import Course
from app.models.discount import Discount
from app.models.discount_course import DiscountCourse
from app.repositories.base import CRUDBase


class CartRepository(CRUDBase):
    def __init__(self):
        super().__init__(Cart)

    def get_user_cart(self, db: Session, user_id: int):
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        discount = (
            select(func.max(Discount.percent))
            .select_from(DiscountCourse)
            .join(Discount, Discount.id == DiscountCourse.discount_id)
            .where(
                DiscountCourse.course_id == Course.id,
                Discount.created_at <= now,
                Discount.expire_at > now,
            )
            .correlate(Course)
            .scalar_subquery()
        )
        return (
            db.query(Cart.id, CartCourse.course_id, discount, Course, CartCourse.id)
            .join(CartCourse, CartCourse.cart_id == Cart.id)
            .join(Course, Course.id == CartCourse.course_id)
            .filter(Cart.user_id == user_id)
            .order_by(CartCourse.id)
            .all()
        )
