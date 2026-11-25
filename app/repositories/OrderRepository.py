from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.Order import Order, OrderStatus
from app.models.course import Course
from app.models.coupon import Coupon
from app.models.order_item import OrderItem
from app.repositories.base import CRUDBase
from app.Schema.order import OrderCreate


class OrderRepository(CRUDBase[Order, OrderCreate]):
    def __init__(self):
        super().__init__(Order)

    def get_user_order(
        self, db: Session, user_id: int, order_id: int, *, for_update: bool = False
    ) -> Order | None:
        query = (
            select(Order)
            .options(selectinload(Order.items).joinedload(OrderItem.course))
            .where(Order.user_id == user_id, Order.id == order_id)
        )
        if for_update:
            query = query.with_for_update()
        return db.scalar(query)

    def get_pending_orders_for_update(self, db: Session, user_id: int) -> list[Order]:
        query = (
            select(Order)
            .options(selectinload(Order.items))
            .where(Order.user_id == user_id, Order.status == OrderStatus.PENDING)
            .order_by(Order.id.desc())
            .with_for_update()
        )
        return list(db.scalars(query))

    def get_order_coupon_code(self, db: Session, coupon_id: int) -> str | None:
        return db.scalar(select(Coupon.code).where(Coupon.id == coupon_id))

    def get_user_orders(self, db: Session, user_id: int) -> list[Order]:
        query = (
            select(Order)
            .options(selectinload(Order.items).joinedload(OrderItem.course))
            .where(Order.user_id == user_id)
            .order_by(Order.id.desc())
        )
        return list(db.scalars(query))

    def get_user_order_item(
        self, db: Session, user_id: int, order_id: int, item_id: int
    ) -> OrderItem | None:
        query = (
            select(OrderItem)
            .options(joinedload(OrderItem.course))
            .join(Order, Order.id == OrderItem.order_id)
            .where(
                Order.user_id == user_id,
                OrderItem.order_id == order_id,
                OrderItem.id == item_id,
            )
        )
        return db.scalar(query)


    def get_teacher_sales(
        self, db: Session, teacher_id: int, start: datetime, end: datetime
    ):
        order_subtotal = (
            select(func.sum(OrderItem.final_price))
            .where(OrderItem.order_id == Order.id)
            .correlate(Order)
            .scalar_subquery()
        )
        query = (
            select(
                Order.paid_at,
                Order.coupon_discount_amount,
                func.sum(OrderItem.final_price).label("teacher_subtotal"),
                order_subtotal.label("order_subtotal"),
            )
            .select_from(Order)
            .join(OrderItem, OrderItem.order_id == Order.id)
            .join(Course, Course.id == OrderItem.course_id)
            .where(
                Course.teacher_id == teacher_id,
                Order.status == OrderStatus.PAID,
                Order.paid_at.between(start, end),
            )
            .group_by(Order.id, Order.paid_at, Order.coupon_discount_amount)
        )
        return db.execute(query).all()
