from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.Schema.user import UserCreate, UserOut , UserProfileUpdate , UserUpdate
from app.service import user_service
from app.dependencies.auth import require_roles ,get_current_user

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/", response_model=UserOut )
def create_user(user: UserCreate, db: Session = Depends(get_db) ,  _: dict = Depends(require_roles("admin"))):
    return user_service.create_user(db, user)


@router.get("/me", response_model=UserOut)
def get_user( db: Session = Depends(get_db) , user_data = Depends(get_current_user)):
    return user_service.get_user_by_id(db, user_data["sub"])


@router.patch("/", response_model=UserOut)
def update_user( user: UserProfileUpdate = Depends(UserProfileUpdate.as_form), db: Session = Depends(get_db) , user_data = Depends(get_current_user)):
    updated = user_service.update_user(db, user, user_data["sub"])
    if not updated:
        raise HTTPException(status_code=404, detail="User not found")
    return updated


@router.delete("/")
def delete_user( db: Session = Depends(get_db) , user_data = Depends(get_current_user)):
    success = user_service.delete_user(db, user_data["sub"])
    if not success:
        raise HTTPException(status_code=404, detail="User not found")

    return {"message": "deleted"}


@router.get("/", response_model=list[UserOut] )
def get_users(db: Session = Depends(get_db) ,  _: dict = Depends(require_roles("admin"))):
    return user_service.get_users(db)