from fastapi.params import Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import random
from app.Schema.student import StudentCreate
from app.models.otp_code import OtpCode
from app.models.user import User
from app.models.role import Role
from app.models.StudentProfile import StudentProfile
from app.Schema.otp import OtpLogin
from app.service.cart_service import cart_service
from app.repositories.base import CRUDBase
from app.core.security import create_access_token
from app.service.student_service import StudentService
from app.Schema.cart import CartCreate

def verify_otp(db: Session, data: OtpLogin, student_service: StudentService, cart_service: cart_service):

    otp = (
        db.query(OtpCode)
        .filter(
            OtpCode.phone_number == data.phone_number,
            OtpCode.code == data.otp_code
        )
        .order_by(OtpCode.id.desc())
        .first()
    )

    if otp is None:
        return {"message": "Invalid OTP"}

    if otp.expire_time < datetime.utcnow():
        return {"message": "OTP has expired"}

    user = (
        db.query(User)
        .filter(User.phone_number == data.phone_number)
        .first()
    )


    if user is None:

        user = User(
            phone_number=data.phone_number,
            username=data.phone_number,
        )

        db.add(user)
        db.commit()
        db.refresh(user)
        cart =  cart_service.create_cart(db, CartCreate(user_id=user.id))
        student_service.create_student(
            db,
            StudentCreate(
                user_id=user.id,
                name=None,
                last_name=None,
                birthday=None
            )
        )

    token = create_access_token({
        "sub": str(user.id),
        "username": user.username,
        "type" : "access",
        "role": user.role.name if user.role else "Student"
    })
    refresh_token  = create_access_token(
        {
            "sub": str(user.id),
            "username": user.username,
            "role": user.role.name if user.role else None,
            "type" : "refresh"
        }
        , timedelta(days=2)
    )
    user.refresh_token = refresh_token
    db.commit()
    db.refresh(user)

    return {
        "access_token": token,
        "refresh_token": refresh_token,
        "id" : user.id ,
        "userName" : user.username,
        "phone_number" : user.phone_number,
        "role": user.role.name if user.role else None
    }

def create_otp(db: Session, phone_number: str):

    otp = (
        db.query(OtpCode)
        .filter(OtpCode.phone_number == phone_number)
        .order_by(OtpCode.id.desc())
        .first()
    )

    if otp and otp.expire_time > datetime.utcnow():
        return {
            "message": "OTP already sent",
            "code": otp.code
        }
    code = str(random.randint(100000, 999999))
    expire_time = datetime.utcnow() + timedelta(minutes=2)
    if otp:
        otp.code = code
        otp.expire_time = expire_time

        db.commit()
        db.refresh(otp)
        return otp
    new_otp = OtpCode(
    phone_number=phone_number,
    code=code,

    expire_time=expire_time
    )

    db.add(new_otp)
    db.commit()
    db.refresh(new_otp)

    return {
        "message": "OTP created successfully",
        "code": code
    }