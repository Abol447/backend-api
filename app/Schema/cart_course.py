from pydantic import BaseModel, ConfigDict
from datetime import datetime
from pydantic import BaseModel, ConfigDict



class CartCourseCreate(BaseModel):
    course_id: int
    cart_id : int

class cart_item (BaseModel) :
    course_id : int

class CartCourseUpdate(BaseModel):
    course_id: int | None = None

class CartCourseResponse(BaseModel):
    id: int
    cart_id: int
    course_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)