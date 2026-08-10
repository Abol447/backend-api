from pydantic import BaseModel, ConfigDict
from datetime import datetime

class StudentCreate(BaseModel):
    name: str | None = None
    user_id: int
    last_name: str | None = None
    birthday : datetime | None = None

class StudentUpdate(BaseModel):
    name: str | None = None
    last_name: str | None = None
    birthday : datetime | None = None

class StudentOut(BaseModel):
    id: int
    user_id: int
    name: str | None = None
    last_name: str | None = None
    birthday : datetime | None = None
    created_at : datetime

    model_config = ConfigDict(from_attributes=True)