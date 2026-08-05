from pydantic import BaseModel , ConfigDict
from datetime import date 
from app.Schema.user import UserOut
class TeacherCreate(BaseModel):
    firstname: str 
    user_id: int
    lastname: str

class TeacherUpdate(BaseModel):
    firstname: str | None = None
    lastname: str | None = None
    birth_date: date | None = None
    national_code: str | None = None
    bio: str | None = None
    education: str | None = None



class TeacherOut(BaseModel):
    id: int
    user_id: int
    firstname: str
    lastname: str
    birth_date: date | None = None
    national_code: str | None = None
    bio: str | None = None
    education: str | None = None
    user : UserOut
    model_config = ConfigDict(from_attributes=True)

class TeacherDetail(BaseModel):
    teacher : TeacherOut  
    rating : float  
    course_count :int
    student_count : int