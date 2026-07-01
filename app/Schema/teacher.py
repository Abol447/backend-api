from pydantic import BaseModel
from datetime import date

class TeacherCreate(BaseModel):
    firstname: str 
    user_id: int
    lastname: str
    email : str 

class TeacherUpdate(BaseModel):
    firstname : str
    lastname : str
    email : str
    birth_date : date | None = None
    national_code : str | None = None
    bio : str | None = None
    education : str | None = None

class TeacherOut(BaseModel):
    id: int
    user_id: int
    email: str
    firstname: str
    lastname: str
    birth_date: date | None = None
    national_code: str | None = None
    bio: str | None = None
    education: str | None = None