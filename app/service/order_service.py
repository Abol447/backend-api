from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.repositories.base import CRUDBase
from app.models.Order import Order, OrderStatus
from app.Schema.order import OrderCreate
from app.exceptions import InternalServerException

import logging

logger = logging.getLogger(__name__)


class order_service:
    def __init__(self, repo: CRUDBase[Order, OrderCreate]):
        self.repo = repo

    def create_oreder(self, db: Session, data_in: OrderCreate):
        try:
            order = self.repo.create(db, data_in)
            logger.info(f"order created {order.id}")
            return order
        except HTTPException:
            raise
        except Exception as e:
            logger.exception(f"can't create order")
