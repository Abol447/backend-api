import logging

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.Schema.order import OrderResponse
from app.exceptions import InternalServerException, NotFoundException
from app.models.Order import Order, OrderStatus
from app.models.order_item import OrderItem
from app.models.user import User
from app.repositories.CartRepository import CartRepository
from app.repositories.OrderRepository import OrderRepository
from app.service.cart_service import calculate_course_discount

logger = logging.getLogger(__name__)


def _snapshot(items: list[OrderItem]):
    return sorted(
        (item.course_id, item.price, item.discount_amount, item.final_price)
        for item in items
    )


class order_service:
    def __init__(self, cart_repo: CartRepository, order_repo: OrderRepository):
        self.cart_repo = cart_repo
        self.order_repo = order_repo

    def create_order(self, db: Session, user_id: int) -> OrderResponse:
        try:
            user = db.scalar(select(User.id).where(User.id == user_id).with_for_update())
            if user is None:
                raise NotFoundException("User")

            cart_rows = self.cart_repo.get_user_cart(db, user_id)
            if not cart_rows:
                raise HTTPException(status_code=400, detail="Cart is empty")

            items = []
            for _, course_id, percent, course, _ in cart_rows:
                price = course.price
                discount_amount = calculate_course_discount(price, percent)
                items.append(
                    OrderItem(
                        course_id=course_id,
                        price=price,
                        discount_amount=discount_amount,
                        final_price=price - discount_amount,
                    )
                )

            pending = self.order_repo.get_pending_orders_for_update(db, user_id)
            snapshot = _snapshot(items)
            existing = next((order for order in pending if _snapshot(order.items) == snapshot), None)
            for order in pending:
                if order is not existing:
                    order.status = OrderStatus.CANCELLED
            if existing is not None:
                response = OrderResponse.model_validate(existing)
                db.commit()
                return response

            order = Order(
                user_id=user_id,
                total_amount=sum(item.final_price for item in items),
                items=items,
            )
            db.add(order)
            db.flush()
            response = OrderResponse.model_validate(order)
            db.commit()
            return response
        except HTTPException:
            db.rollback()
            raise
        except Exception as exc:
            db.rollback()
            logger.exception("Failed to create order for user %s", user_id)
            raise InternalServerException(message="Failed to create order") from exc


    def get_order(self, db: Session, user_id: int, order_id: int) -> OrderResponse:
        try:
            order = self.order_repo.get_user_order(db, user_id, order_id)
            if order is None:
                raise NotFoundException("Order")
            response = OrderResponse.model_validate(order)
            if order.coupon_id is not None:
                response.coupon_code = self.order_repo.get_order_coupon_code(db, order.coupon_id)
            return response
        except HTTPException:
            raise
        except Exception as exc:
            logger.exception("Failed to get order %s", order_id)
            raise InternalServerException("Failed to get order") from exc

    def get_orders(self, db: Session, user_id: int) -> list[OrderResponse]:
        try:
            return [
                OrderResponse.model_validate(order)
                for order in self.order_repo.get_user_orders(db, user_id)
            ]
        except Exception as exc:
            logger.exception("Failed to list orders for user %s", user_id)
            raise InternalServerException("Failed to list orders") from exc

    def cancel_order(self, db: Session, user_id: int, order_id: int) -> OrderResponse:
        try:
            order = self.order_repo.get_user_order(db, user_id, order_id, for_update=True)
            if order is None:
                raise NotFoundException("Order")
            if order.status not in (OrderStatus.PENDING, OrderStatus.CANCELLED):
                raise HTTPException(status_code=409, detail="Only pending orders can be cancelled")

            order.status = OrderStatus.CANCELLED
            response = OrderResponse.model_validate(order)
            db.commit()
            return response
        except HTTPException:
            db.rollback()
            raise
        except Exception as exc:
            db.rollback()
            logger.exception("Failed to cancel order %s", order_id)
            raise InternalServerException("Failed to cancel order") from exc
