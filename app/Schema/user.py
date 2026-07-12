from pydantic import  BaseModel
from datetime import datetime
from typing import Optional

class UserOut (BaseModel):
    id  : int
    avatar: Optional[str] = None
    role_id : int | None
    username :str
    phone_number : Optional[str] = None
    created_at : datetime

class UserCreate (BaseModel) : 
    avatar : str 
    role_id : int
    username :str
    password : str
    phone_number : str

class UserUpdate (BaseModel) : 
    avatar : str | None = None
    role_id : int | None = None
    username :str | None = None
    phone_number : str | None = None

