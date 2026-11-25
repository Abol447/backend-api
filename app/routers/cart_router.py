from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.Schema.cart import CartUser
from app.Schema.cart_course import CartCourseResponse, cart_item
from app.core.database import get_db
from app.dependencies.auth import get_current_user
from app.repositories.CartRepository import CartRepository
from app.repositories.CouponUsage_repository import CouponUsageRepository
from app.service.cart_service import cart_service

router = APIRouter(prefix="/cart", tags=["cart"])


def get_cart_service() -> cart_service:
    return cart_service(CartRepository(), CouponUsageRepository())


@router.get("", response_model=CartUser)
def get_cart(
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
    service: cart_service = Depends(get_cart_service),
):
    return service.get_cart_user(db, user["sub"])


@router.post("/items", response_model=CartCourseResponse, status_code=status.HTTP_201_CREATED)
def add_cart_item(
    data: cart_item,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
    service: cart_service = Depends(get_cart_service),
):
    return service.add_course(db, user["sub"], data.course_id)


@router.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_cart_item(
    item_id: int,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
    service: cart_service = Depends(get_cart_service),
):
    service.remove_item(db, user["sub"], item_id)


@router.delete("/items", status_code=status.HTTP_204_NO_CONTENT)
def clear_cart(
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
    service: cart_service = Depends(get_cart_service),
):
    service.clear_cart(db, user["sub"])
