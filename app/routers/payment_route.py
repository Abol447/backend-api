from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.dependencies.auth import get_current_user 
from app.core.database import get_db  
from app.repositories.base import CRUDBase
from app.models.payment import Payment
from app.Schema.payment import PaymentCreate, PaymentUpdate, PaymentResponse 
from app.service.payment_service import PaymentService  
from app.service.cart_service import cart_service
from app.models.cart import Cart
from app.Schema.cart import CartCreate , CartUpdate

router = APIRouter(prefix="/payments", tags=["Payments"])


def get_payment_service() -> PaymentService:
    repo = CRUDBase(Payment)
    return PaymentService(repo)


def get_cart_service () -> cart_service:
    repo  = CRUDBase[Cart , CartCreate , CartUpdate] (Cart)
    return cart_service(repo)

@router.post("/", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
def create_payment(
    db: Session = Depends(get_db),
    service: PaymentService = Depends(get_payment_service),
    user : dict = Depends(get_current_user),
    cart_service : cart_service = Depends(get_cart_service)
):
    return service.create_payment(db, user["sub"] ,  cart_service)


@router.get("/{payment_id}", response_model=PaymentResponse)
def get_payment(
    payment_id: int,
    db: Session = Depends(get_db),
    service: PaymentService = Depends(get_payment_service),
):
    return service.get_payment(db, payment_id)


@router.get("/", response_model=list[PaymentResponse])
def get_payments(
    db: Session = Depends(get_db),
    service: PaymentService = Depends(get_payment_service),
):
    return service.get_payments(db)


@router.put("/{payment_id}", response_model=PaymentResponse)
def update_payment(
    payment_id: int,
    payment_data: PaymentUpdate,
    db: Session = Depends(get_db),
    service: PaymentService = Depends(get_payment_service),
):
    return service.update(db, payment_id, payment_data)


@router.delete("/{payment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_payment(
    payment_id: int,
    db: Session = Depends(get_db),
    service: PaymentService = Depends(get_payment_service),
):
    service.delete(db, payment_id)