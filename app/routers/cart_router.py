from app.core.database import get_db
from app.models.cart import Cart
from app.Schema.cart import CartCreate , CartResponse , CartUpdate
from app.repositories.base import CRUDBase
from fastapi import APIRouter , Depends
from app.service.cart_service import cart_services

 
router = APIRouter(
    prefix= "/cart" , 
    tags=["cart"]
)

def get_cart_service () :
    repo  = CRUDBase(Cart)
    return cart_services (repo)



