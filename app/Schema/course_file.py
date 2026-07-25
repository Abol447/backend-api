from fastapi import Form
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class CourseFileCreate(BaseModel):
    course_id: int
    course_file : Optional[str] = None

    @classmethod
    def as_form(
        cls,
        course_id: int = Form(...),
        course_file : Optional[str] = Form(...)
    ):
        return cls(
            course_id=course_id,
            course_file = course_file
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