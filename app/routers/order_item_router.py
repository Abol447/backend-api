from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.Schema.order_item import OrderItemResponse
from app.core.database import get_db
from app.dependencies.auth import get_current_user
from app.repositories.OrderRepository import OrderRepository
from app.service.order_item_service import OrderItemService

router = APIRouter(prefix="/order/{order_id}/items", tags=["order items"])


def get_order_item_service() -> OrderItemService:
    return OrderItemService(OrderRepository())


@router.get("", response_model=list[OrderItemResponse])
def get_order_items(
    order_id: int,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
    service: OrderItemService = Depends(get_order_item_service),
):
    return service.get_items(db, user["sub"], order_id)


@router.get("/{item_id}", response_model=OrderItemResponse)
def get_order_item(
    order_id: int,
    item_id: int,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
    service: OrderItemService = Depends(get_order_item_service),
):
    return service.get_item(db, user["sub"], order_id, item_id)
