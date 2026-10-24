from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.Schema.auth import refreshToken
from app.core.database import SessionLocal
from app.Schema.auth import user_login , reset_password 
from app.Schema.user import UserCreate , UserOut , SetPasswordResponse
from app.service.auth_service import login , refresh_token as ref , changePassword  , set_password
from app.service.user_service import create_user
from app.dependencies.auth import get_current_user
from app.Schema.auth import Pass , OtpRequest

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/login")
def login_user(
    user_data: user_login,
    db: Session = Depends(get_db)
):
    token = login(db, user_data)

    if token is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    return {
        "data": token,
        "token_type": "bearer"
    }


@router.post("/refreshToken")
def refresh_token (
    
    refresh : refreshToken  , 
    db : Session = Depends(get_db)
):
    return ref(db, refresh)


@router.post("/Register")
def Register(user_data : UserCreate , db: Session = Depends(get_db) ) :
    return create_user(db, user_data)

@router.post("/change-password")
def change_password(
    user_data: Pass,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return changePassword(
        user_data=user_data,
        db=db,
        user_id=int(current_user["sub"])
    )


@router.post ("/set_password" , response_model= SetPasswordResponse)
def set_pssword (
    user_data : reset_password , 
    db:Session = Depends(get_db),
    current_user = Depends (get_current_user)
):
  return  set_password (user_data , db  , current_user["sub"])


