from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import random
from app.Schema.student import StudentCreate
from app.models.otp_code import OtpCode
from app.models.user import User
from app.Schema.otp import OtpLogin ,  CreateOtp , OtpRequest
from app.service.cart_service import cart_service
from app.repositories.base import CRUDBase
from app.core.security import create_access_token
from app.service.student_service import StudentService
from app.Schema.cart import CartCreate
import logging
# [Cline] Added: logging import.
from fastapi import HTTPException
# [Cline] Added: HTTPException import for re-raising known HTTP errors.
from app.exceptions import InternalServerException , BadRequestException
# [Cline] Added: InternalServerException import for error handling.

logger = logging.getLogger(__name__)
# [Cline] Added: module-level logger.


def verify_phoneNumber(db : Session , data : OtpRequest , user_id , purpose):
    # [Cline] Changed: wrapped in try/except with logging (was unprotected).
    try:
        otp_check = check_otp(db=db , phoneNumber= data.phone_number , otp_code=data.otp_code)
        # [Cline] Changed: replaced print(user_id) with logger.debug.
        logger.debug("verify_phoneNumber user_id=%s", user_id)
        if otp_check["check"]!= True :
            raise BadRequestException(otp_check["message"])
        user = (
            db.query(User)
            .filter(User.id == user_id)
            .first()
        )

        user.phone_number = data.phone_number
        user.phone_verified = True
        db.commit()
        db.refresh(user)


        token = create_access_token({
            "sub": str(user.id),
            "type" : "access",
            "role": user.role.name if user.role else "Student"
        })
        refresh_token  = create_access_token(
            {
                "sub": str(user.id),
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
    except HTTPException:
        raise
    except Exception:
        db.rollback()
        logger.exception("failed to verify phone number")
        raise InternalServerException(message="failed to verify phone number")


def verify_otp(db: Session, data: OtpLogin, student_service: StudentService, cart_service: cart_service):
    # [Cline] Changed: wrapped in try/except with logging (was unprotected).
    try:

        otp_check = check_otp(db=db , phoneNumber= data.phone_number , otp_code=data.otp_code)

        if otp_check["check"] != True :
            raise BadRequestException( otp_check["message"])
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
            "type" : "access",
            "role": user.role.name if user.role else "Student"
        })
        refresh_token  = create_access_token(
            {
                "sub": str(user.id),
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
    except HTTPException:
        raise
    except Exception:
        db.rollback()
        logger.exception("failed to verify otp")
        raise InternalServerException(message="failed to verify otp")
def check_otp (db :Session , otp_code , phoneNumber):
    # [Cline] Changed: wrapped in try/except with logging (was unprotected).
    try:
        otp = (
            db.query(OtpCode)
            .filter(
                OtpCode.phone_number == phoneNumber,
                OtpCode.code == otp_code
            )
            .order_by(OtpCode.id.desc())
            .first()
        )


        if otp is None:
            return {"message": "Invalid OTP" , "check" : False}

        if otp.expire_time < datetime.utcnow():
            return {"message": "OTP has expired" , "check" : False}

        return {"message": "code is correct" , "check" : True}
    except HTTPException:
        raise
    except Exception:
        logger.exception("failed to check otp")
        raise InternalServerException(message="failed to check otp")

def create_otp(db: Session, data: CreateOtp):
    # [Cline] Changed: wrapped in try/except with logging (was unprotected).
    try:

        otp = (
            db.query(OtpCode)
            .filter(OtpCode.phone_number == data.phone_number)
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
            logger.info("otp regenerated for phone=%s", data.phone_number)
            return otp
        new_otp = OtpCode(
        phone_number=data.phone_number,
        code=code,
        purpose=data.purpose,

        expire_time=expire_time
        )

        db.add(new_otp)
        db.commit()
        db.refresh(new_otp)
        logger.info("otp created for phone=%s", data.phone_number)

        return {
            "message": "OTP created successfully",
            "code": code
        }
    except HTTPException:
        raise
    except Exception:
        db.rollback()
        logger.exception("failed to create otp")
        raise InternalServerException(message="failed to create otp")