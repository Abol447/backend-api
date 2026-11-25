from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.models.discount import Discount
from app.models.coupon import Coupon
from app.core.database import get_db
from app.dependencies.auth import get_current_user
from app.Schema.coupon import CouponApplicationResponse, CouponApply
from app.service.coupon_service import CouponService
from app.Schema.coupon import CouponCreate, CouponOut , CouponBase , CouponUpdate

from app.service.discount_service import DiscountService

from app.repositories.base import CRUDBase


router = APIRouter(
    prefix="/coupon",
    tags=["coupon"]
)

def get_coupon_service () :
    discount_repo = CRUDBase(Discount)
    coupon_repo = CRUDBase(Coupon)
    return CouponService(discount_repo , coupon_repo)


@router.post("/orders/{order_id}/apply", response_model=CouponApplicationResponse)
def apply_coupon(
    order_id: int,
    data: CouponApply,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
    service: CouponService = Depends(get_coupon_service),
):
    return service.apply_to_order(db, order_id, int(user["sub"]), data.code)


@router.post(
    "/coupon",
    response_model=CouponOut
)
def create_coupon(
    data: CouponBase,
    service: DiscountService = Depends(get_coupon_service),
    db: Session = Depends(get_db)
):

    return service.create(
        db,
        data
    )

@router.get(
    "",
    response_model=list[CouponOut]
)
def get_coupons(
    db: Session = Depends(get_db),
    service: CouponService = Depends(get_coupon_service)
):
    return service.get_all(db)


@router.get(
    "/{coupon_id}",
    response_model=CouponOut
)
def get_coupon(
    coupon_id: int,
    db: Session = Depends(get_db),
    service: CouponService = Depends(get_coupon_service)
):
    return service.get_by_id(
        db,
        coupon_id
    )


@router.put(
    "/{coupon_id}",
    response_model=CouponOut
)
def update_coupon(
    coupon_id: int,
    data: CouponUpdate,
    db: Session = Depends(get_db),
    service: CouponService = Depends(get_coupon_service)
):
    return service.update(
        db,
        coupon_id,
        data
    )


@router.delete(
    "/{coupon_id}"
)
def delete_coupon(
    coupon_id: int,
    db: Session = Depends(get_db),
    service: CouponService = Depends(get_coupon_service)
):
    return service.delete(
        db,
        coupon_id
    )