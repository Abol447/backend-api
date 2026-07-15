from pydantic import BaseModel


class DiscountCourseCreate(BaseModel):

    discount_id: int

    course_id: int


class DiscountCourseUpdate(BaseModel) : 
    course_id: int



class DiscountCourseResponse(BaseModel):

    id: int

    discount_id: int

    course_id: int


    class Config:
        from_attributes = True