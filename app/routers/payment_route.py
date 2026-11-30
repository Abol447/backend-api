from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.dependencies.auth import get_current_user, require_roles
from app.core.database import get_db  
from app.repositories.payment_repository import payment_repository
from app.Schema.payment import PaymentRequest, PaymentUpdate, PaymentOut 
from app.service.payment_service import PaymentService  
from app.routers.teacher_transaction_router import get_teacher_transaction_service

router = APIRouter(prefix="/payments", tags=["Payments"])


def get_payment_service() -> PaymentService:
    payment_repo = payment_repository()
    return PaymentService(
        payment_repo=payment_repo,
        transaction_service=get_teacher_transaction_service(),
    )




@router.post("/", response_model=PaymentOut, status_code=status.HTTP_201_CREATED)
def create_payment(
    payment_request: PaymentRequest,
    db: Session = Depends(get_db),
    service: PaymentService = Depends(get_payment_service),
    user : dict = Depends(get_current_user),
):
    return service.create_payment(db, int(user["sub"]), payment_request.order_id)


@router.get("/{payment_id}", response_model=PaymentOut)
def get_payment(
    payment_id: int,
    db: Session = Depends(get_db),
    service: PaymentService = Depends(get_payment_service),
    user: dict = Depends(get_current_user),
):
    return service.get_payment(db, payment_id, user["sub"])


@router.get("/", response_model=list[PaymentOut])
def get_payments(
    db: Session = Depends(get_db),
    service: PaymentService = Depends(get_payment_service),
    user: dict = Depends(get_current_user),
):
    return service.get_payments(db, user["sub"])


@router.put("/{payment_id}", response_model=PaymentOut)
def update_payment(
    payment_id: int,
    payment_data: PaymentUpdate,
    db: Session = Depends(get_db),
    service: PaymentService = Depends(get_payment_service),
    user: dict = Depends(require_roles("admin")),
):
    return service.update(db, payment_id, payment_data)


@router.delete("/{payment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_payment(
    payment_id: int,
    db: Session = Depends(get_db),
    service: PaymentService = Depends(get_payment_service),
    user: dict = Depends(require_roles("admin")),
):
    service.delete(db, payment_id)
