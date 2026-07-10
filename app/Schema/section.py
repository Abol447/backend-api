from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class CourseSectionCreate(BaseModel):
    course_id: int
    title: str
    order_index: int = 1


class CourseSectionUpdate(BaseModel):
    title: Optional[str] = None
    order_index: Optional[int] = None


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