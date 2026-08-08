from app.core.database import get_db
from app.repositories.CouponUsage_repository import CouponUsageRepository 
from fastapi import APIRouter , Depends
from app.repositories.CartRepository  import CartRepository
from app.Schema.cart import CartUser
from sqlalchemy.orm import Session
from app.service.cart_service import cart_service
from app.dependencies.auth import get_current_user

router = APIRouter(
    prefix= "/cart" , 
    tags=["cart"]
)
def get_cart_service():
    cart_repo = CartRepository()
    coupon_repo = CouponUsageRepository()

    return cart_service(
        cart_repo,
        coupon_repo
    )

@router.get("" , response_model= CartUser)
def get_cart(
    db : Session = Depends(get_db),
    user  :dict = Depends(get_current_user),
    service : cart_service =  Depends(get_cart_service)
):
    return service.get_cart_user(db , user["sub"])
