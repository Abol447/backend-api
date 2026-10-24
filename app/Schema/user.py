from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional
from app.Schema.student import StudentOut
from fastapi import Form, UploadFile, File
class UserBase(BaseModel):
    username: str
    avatar: Optional[str] = None
    phone_number: Optional[str] = None
    role_id: Optional[int] = None
    email: Optional[str] = None
    is_email_verified: bool = False
    is_phone_verified: bool = False


class UserCreate(UserBase):
    password: str

class SetPasswordResponse(BaseModel):
    message: str

class UserUpdate(BaseModel):
    avatar: Optional[str] = None
    role_id: Optional[int] = None
    username: Optional[str] = None
    phone_number: Optional[str] = None
    password: Optional[str] = None
    is_phone_verified : Optional[bool] = None
    email :Optional[str] = None
    is_email_verified : Optional[bool] = None

class UserOut(UserBase):
    id: int
    student_profile:StudentOut | None
    created_at: datetime
    

    model_config = ConfigDict(
        from_attributes=True
    )


class UserProfileUpdate(BaseModel):
    username: str | None = None
    name: str | None = None
    last_name: str | None = None
    avatar: UploadFile | None = None
    email : str | None = None
    birthday : datetime | None = None
    @classmethod
    def as_form(
        cls,
        username: str = Form(...),
        name: str | None = Form(None),
        last_name: str | None = Form(None),
        email : str | None = Form(None),
        birthday : str | None = Form(None),
        avatar: UploadFile | None = File(None),
    ):
        return cls(
            username=username,
            name=name,
            birthday = birthday ,
            last_name=last_name,
            avatar=avatar,
            email = email
        )

class UserReviewResponse(BaseModel):
    username: str

    model_config = ConfigDict(from_attributes=True)