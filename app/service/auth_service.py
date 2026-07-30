from sqlalchemy.orm import Session
from app.core.security import decode_token
from app.models.user import User
from app.Schema.auth import user_login , refreshToken , Pass , reset_password , OtpRequest
from app.core.security import (
    verify_password,
    create_access_token,
    hash_password
)

from app.exceptions import NotFoundException  , UnauthorizedException
from datetime import datetime , timedelta

# def logout(db :Session )


def otp_req (
    db : Session , 
    user_id : int , 
    data_in : OtpRequest
):
    user =  db.query(User).filter(
        User.id == user_id
    ).first()

    if user is None : 
        return  "user not founed"


def login(
    db: Session,
    user_data: user_login
):

    user = db.query(User)\
        .filter(User.username == user_data.user_name)\
        .first()

    if user is None:
        return None

    if not verify_password(
        user_data.password,
        user.password_hash
    ):
        return None

    token = create_access_token(
        {
            "sub": str(user.id),
            "role": user.role.name if user.role else None,
            "type": "access"
        }
    )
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

def refresh_token(token: refreshToken):

    if token.refreshToken is None :
        raise UnauthorizedException("token is null")

    payload = decode_token(token.refreshToken)

    if payload is None:
        return "Invalid or expired refresh token"

    if payload["type"] != "refresh":
        return "Invalid token"

    access_token = create_access_token(
        {
            "sub": payload["sub"],
            "role": payload["role"],
            "type": "access"
        }
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


def set_password (user_data : reset_password , db: Session , user_id) : 
    user_db =  db.query(User).filter(User.id == user_id).first()
    if user_db is None :
        raise NotFoundException("user")
    pass_hash = hash_password(user_data.new_pass)
    user_db.password_hash = pass_hash
    db.commit()
    db.refresh(user_db)
    return user_db
        

def changePassword (user_data : Pass, db:Session , user_id):
    user_db = db.query(User).filter(User.id == user_id).first()
    if user_db is None:
        return "user not found"
    if (verify_password(user_data.pre_pass , user_db.password_hash)):
        new_pass = hash_password(user_data.new_pass)
        
        user_db.password_hash = new_pass
        db.commit()
        return "password is changed"
    return "password is wrong"
