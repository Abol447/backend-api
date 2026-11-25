import logging

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.Schema.order_item import OrderItemResponse
from app.exceptions import InternalServerException, NotFoundException
from app.repositories.OrderRepository import OrderRepository

logger = logging.getLogger(__name__)


class OrderItemService:
    def __init__(self, order_repo: OrderRepository):
        self.order_repo = order_repo

    def get_items(
        self, db: Session, user_id: int, order_id: int
    ) -> list[OrderItemResponse]:
        try:
            order = self.order_repo.get_user_order(db, user_id, order_id)
            if order is None:
                raise NotFoundException("Order")
            return [OrderItemResponse.model_validate(item) for item in order.items]
        except HTTPException:
            raise
        except Exception as exc:
            logger.exception("Failed to list items for order %s", order_id)
            raise InternalServerException("Failed to list order items") from exc

    def get_item(
        self, db: Session, user_id: int, order_id: int, item_id: int
    ) -> OrderItemResponse:
        try:
            item = self.order_repo.get_user_order_item(db, user_id, order_id, item_id)
            if item is None:
                raise NotFoundException("Order item")
            return OrderItemResponse.model_validate(item)
        except HTTPException:
            raise
        except Exception as exc:
            logger.exception("Failed to get item %s from order %s", item_id, order_id)
            raise InternalServerException("Failed to get order item") from exc
