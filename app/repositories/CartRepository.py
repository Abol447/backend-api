from app.repositories.base import CRUDBase
from app.models.cart import Cart
from sqlalchemy.orm import Session
from app.models.cart_course import CartCourse
from app.models.course import Course
from app.models.discount import Discount
from app.models.discount_course import DiscountCourse


class CartRepository(CRUDBase):
    def __init__(self):
        super().__init__(Cart)

    def get_user_cart(self , db : Session , user_id):
        query = db.query(Cart.id , CartCourse.course_id , Discount.percent , Course , CartCourse.id).join(
            CartCourse , 
            CartCourse.cart_id == Cart.id
        ).outerjoin(
            Course,
            Course.id == CartCourse.course_id
        ).outerjoin(
            DiscountCourse , 
            DiscountCourse.course_id == Course.id
        ).outerjoin(
            Discount , 
            Discount.id == DiscountCourse.discount_id
        ).filter(
            user_id == Cart.user_id
        ).all()

        return query