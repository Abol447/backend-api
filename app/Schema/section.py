from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict
from app.Schema.lesson import LessonResponseSection

class CourseSectionCreate(BaseModel):
    course_id: int
    title: str
    order_index: Optional[int] = None


class CourseSectionUpdate(BaseModel):
    title: Optional[str] = None
    order_index: Optional[int] = None



class SectionForCourse(BaseModel):
    id: int
    title: str
    order_index: int
    lessons: list[LessonResponseSection]

    model_config = ConfigDict(from_attributes=True)
class CourseSectionResponse(BaseModel):
    id: int
    course_id: int
    title: str
    order_index: int

    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True
    }

class UpdateOrder(BaseModel):
    id : int 
    order_index: int