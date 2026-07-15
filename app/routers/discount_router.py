from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.models.discount import Discount
from app.core.database import get_db
from app.Schema.discount import (
    DiscountCreate,
    DiscountUpdate,
    DiscountResponse
)

from app.service.discount_service import DiscountService
from app.repositories.base import CRUDBase


router = APIRouter(
    prefix="/discounts",
    tags=["Discounts"]
)


def get_discount_service():
    repo = CRUDBase(Discount)
    return DiscountService(repo)



@router.post(
    "",
    response_model=DiscountResponse
)
def create_discount(
    data: DiscountCreate,
    db: Session = Depends(get_db),
    service: DiscountService = Depends(get_discount_service)
):
    return service.create_discount(
        db,
        data
    )



@router.get(
    "",
    response_model=list[DiscountResponse]
)
def get_discounts(
    db: Session = Depends(get_db),
    service: DiscountService = Depends(get_discount_service)
):
    return service.get_discounts(
        db
    )



@router.get(
    "/{discount_id}",
    response_model=DiscountResponse
)
def get_discount(
    discount_id: int,
    db: Session = Depends(get_db),
    service: DiscountService = Depends(get_discount_service)
):
    return service.get_discount(
        db,
        discount_id
    )



@router.put(
    "/{discount_id}",
    response_model=DiscountResponse
)
def update_discount(
    discount_id: int,
    data: DiscountUpdate,
    db: Session = Depends(get_db),
    service: DiscountService = Depends(get_discount_service)
):
    return service.update_discount(
        db,
        discount_id,
        data
    )



@router.delete(
    "/{discount_id}"
)
def delete_discount(
    discount_id: int,
    db: Session = Depends(get_db),
    service: DiscountService = Depends(get_discount_service)
):

    service.delete_discount(
        db,
        discount_id
    )

    return {
        "message": "discount deleted successfully"
    }