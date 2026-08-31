from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.models.cart import Cart
from app.core.database import get_db
from app.service.cart_service import cart_service
from app.Schema.otp import CreateOtp, OtpLogin
from app.models import StudentProfile
from app.service import otp_service
from app.service.student_service import StudentService
from app.Schema.otp import OtpRequest
from app.dependencies.auth import get_current_user
from app.repositories.base import CRUDBase
from app.models.coupon import Coupon
from app.models.StudentProfile import StudentProfile

router = APIRouter(prefix="/auth", tags=["Authentication"])


def get_cart_service():
    return cart_service(CRUDBase(Cart), coupon_repo=CRUDBase(Coupon))


def get_student_service():
    return StudentService(CRUDBase(StudentProfile))


@router.post("/send-otp")
def send_otp(
    data: CreateOtp,
    db: Session = Depends(get_db),
):
    return otp_service.create_otp(db, data)


@router.post("/verify-otp")
def verify_otp(
    data: OtpLogin,
    db: Session = Depends(get_db),
    student_service: StudentService = Depends(get_student_service),
    cart_service: cart_service = Depends(get_cart_service),
):
    return otp_service.verify_otp(db, data, student_service, cart_service)


@router.post("/change-phone/request")
def request_change_phone(
    data: OtpRequest,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return otp_service.verify_phoneNumber(
        db=db, data=data, purpose="CHANGE_PHONE", user_id=user["sub"]
    )
