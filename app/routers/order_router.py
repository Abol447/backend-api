from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.Schema.order import OrderResponse
from app.core.database import get_db
from app.dependencies.auth import get_current_user
from app.repositories.CartRepository import CartRepository
from app.repositories.OrderRepository import OrderRepository
from app.service.order_service import order_service

router = APIRouter(prefix="/order", tags=["order"])


def get_order_service() -> order_service:
    return order_service(CartRepository(), OrderRepository())


@router.post("", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
    service: order_service = Depends(get_order_service),
):
    return service.create_order(db, user["sub"])


@router.get("", response_model=list[OrderResponse])
def get_orders(
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
    service: order_service = Depends(get_order_service),
):
    return service.get_orders(db, user["sub"])


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
    service: order_service = Depends(get_order_service),
):
    return service.get_order(db, user["sub"], order_id)


@router.post("/{order_id}/cancel", response_model=OrderResponse)
def cancel_order(
    order_id: int,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
    service: order_service = Depends(get_order_service),
):
    return service.cancel_order(db, user["sub"], order_id)
