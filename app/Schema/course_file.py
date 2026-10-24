from fastapi import Form
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class CourseFileCreate(BaseModel):
    course_id: int
    file_url : Optional[str] = None
    lesson_id :  int 

    @classmethod
    def as_form(
        cls,
        course_id: int = Form(...),
        lesson_id: int = Form(...),
        file_url : Optional[str] = Form(None)
    ):
        return cls(
            course_id=course_id,
            file_url = file_url,
            lesson_id = lesson_id 
        )

class CourseUpdate(BaseModel) :
    pass

class CourseFileOut(BaseModel):
    id: int
    course_id: int
    file_url: str
    updated_at : datetime 
    created_at : datetime
    class Config:
        from_attributes = True