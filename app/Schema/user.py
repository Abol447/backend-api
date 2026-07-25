from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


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
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )

class UserReviewResponse(BaseModel):
    username: str

    model_config = ConfigDict(from_attributes=True)