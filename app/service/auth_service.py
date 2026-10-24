import logging
from datetime import timedelta

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.exceptions import (
    BadRequestException,
    InternalServerException,
    NotFoundException,
    UnauthorizedException,
)
from app.models.user import User
from app.Schema.auth import (
    OtpRequest,
    Pass,
    refreshToken,
    reset_password,
    user_login,
)

logger = logging.getLogger(__name__)

REFRESH_TOKEN_EXPIRE = timedelta(days=2)


def _get_user_or_404(db: Session, user_id: int) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise NotFoundException("user")
    return user


def otp_req(db: Session, user_id: int, data_in: OtpRequest):
    try:
        _get_user_or_404(db, user_id)
        return {"message": "otp request received"}
    except HTTPException:
        raise
    except Exception:
        logger.exception("failed to handle otp request")
        raise InternalServerException(message="failed to handle otp request")


def login(db: Session, user_data: user_login):
    try:
        user = (
            db.query(User)
            .filter(User.username == user_data.user_name)
            .first()
        )

        if user is None or not verify_password(
            user_data.password, user.password_hash
        ):
            raise UnauthorizedException("invalid username or password")

        role_name = user.role.name if user.role else None

        access_token = create_access_token(
            {"sub": str(user.id), "role": role_name, "type": "access"}
        )
        refresh_token_value = create_access_token(
            {"sub": str(user.id), "role": role_name, "type": "refresh"},
            REFRESH_TOKEN_EXPIRE,
        )

        user.refresh_token = refresh_token_value
        db.commit()
        logger.info("user logged in id=%s", user.id)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token_value,
            "id": user.id,
            "userName": user.username,
            "phone_number": user.phone_number,
            "role": role_name,
        }
    except HTTPException:
        raise
    except Exception:
        db.rollback()
        logger.exception("failed to log in")
        raise InternalServerException(message="failed to log in")


def refresh_token(db: Session, token: refreshToken):
    try:
        if not token.refreshToken:
            raise UnauthorizedException("refresh token is required")

        payload = decode_token(token.refreshToken)
        if payload is None:
            raise UnauthorizedException("invalid or expired refresh token")

        if payload.get("type") != "refresh":
            raise UnauthorizedException("invalid token type")

        sub = payload.get("sub")
        if sub is None or not str(sub).isdigit():
            raise UnauthorizedException("invalid refresh token")

        user = db.query(User).filter(User.id == int(sub)).first()
        if user is None or user.refresh_token != token.refreshToken:
            raise UnauthorizedException("refresh token is revoked or invalid")

        access_token = create_access_token(
            {
                "sub": str(user.id),
                "role": user.role.name if user.role else None,
                "type": "access",
            }
        )

        return {"access_token": access_token, "token_type": "bearer"}
    except HTTPException:
        raise
    except Exception:
        logger.exception("failed to refresh token")
        raise InternalServerException(message="failed to refresh token")


def set_password(user_data: reset_password, db: Session, user_id: int):
    try:
        user = _get_user_or_404(db, user_id)

        user.password_hash = hash_password(user_data.new_pass)
        user.refresh_token = None
        db.commit()

        logger.info("password set for user id=%s", user_id)
        return {"message": "password has been set successfully"}
    except HTTPException:
        raise
    except Exception:
        db.rollback()
        logger.exception("failed to set password")
        raise InternalServerException(message="failed to set password")


def changePassword(user_data: Pass, db: Session, user_id: int):
    try:
        user = _get_user_or_404(db, user_id)

        if user.password_hash is None :
            return set_password(user_data=reset_password(new_pass=user_data.new_pass) , db=db , user_id=user_id)
             
        if not verify_password(user_data.pre_pass, user.password_hash):
            raise BadRequestException(message="current password is wrong")

        user.password_hash = hash_password(user_data.new_pass)
        user.refresh_token = None
        db.commit()

        logger.info("password changed for user id=%s", user_id)
        return {"message": "password has been changed successfully"}
    except HTTPException:
        raise
    except Exception:
        db.rollback()
        logger.exception("failed to change password")
        raise InternalServerException(message="failed to change password")