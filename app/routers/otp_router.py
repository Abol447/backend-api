from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.Schema.otp import CreateOtp, OtpLogin
from app.models import StudentProfile
from app.service import otp_service
from app.service.student_service import StudentService
from app.repositories.base import CRUDBase 
from app.models.StudentProfile import StudentProfile 
router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


def get_student_service():
    return StudentService(CRUDBase(StudentProfile))
@router.post("/send-otp")
def send_otp(
    data: CreateOtp,
    db: Session = Depends(get_db)
):
    return otp_service.create_otp(db, data.phone_number)


@router.post("/verify-otp")
def verify_otp(
    data: OtpLogin,
    db: Session = Depends(get_db),
    student_service: StudentService = Depends(get_student_service)
):
    return otp_service.verify_otp(db, data, student_service)