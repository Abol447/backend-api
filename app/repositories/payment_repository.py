from app.models.payment import Payment
from app.models.cart import Cart
from app.models.discount import Discount 
from app.models.cart_course import CartCourse
from app.models.coupon import Coupon 
from app.models.course import Course
from app.models.discount_course import DiscountCourse
from app.repositories.base import CRUDBase
from app.Schema.payment import PaymentCreate , PaymentUpdate
from sqlalchemy.orm import Session 



class payment_repository (CRUDBase[Payment , PaymentCreate , PaymentUpdate]) : 
    def __init__(self):
        super().__init__(Payment)

    def payment_amount( self ,db: Session, cart_id: int):

        courses = (
            db.query(
                Course.price,
                Discount.percent
            )
            .join(
                CartCourse,
                CartCourse.course_id == Course.id
            )
            .outerjoin(
                DiscountCourse,
                DiscountCourse.course_id == Course.id
            )
            .outerjoin(
                Discount,
                Discount.id == DiscountCourse.discount_id
            )
            .filter(
                CartCourse.cart_id == cart_id
            )
            .all()
        )


        original_amount = 0
        discount_amount = 0


        for price, percent in courses:

            original_amount += price

            if percent:
                discount_amount += price * percent / 100


        final_amount = original_amount - discount_amount


        return {
            "original_amount": original_amount,
            "discount_amount": discount_amount,
            "amount": final_amount
        }