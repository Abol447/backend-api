from datetime import datetime
from typing import Optional
from app.Schema.user import  UserReviewResponse 
from pydantic import BaseModel, ConfigDict, Field


class CourseReviewCreate(BaseModel):
    course_id: int
    user_id : int | None = None
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None


class CourseReviewUpdate(BaseModel):
    rating: Optional[int] = Field(None, ge=1, le=5)

    comment: Optional[str] = None


class courseRating (BaseModel) :
    rating: int

class CourseReviewResponse(BaseModel):
    id: int
    course_id: int
    user_id: int
    rating: int
    comment: Optional[str]
    created_at: datetime
    updated_at: datetime
    user : UserReviewResponse
    model_config = ConfigDict(from_attributes=True)