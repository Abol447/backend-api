from datetime import datetime
from pydantic import BaseModel, ConfigDict


class WishlistResponse(BaseModel):
    id: int
    user_id: int
    course_id: int
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )

class WishlistUpdate(BaseModel):
    course_id: int | None = None

class WishlistCreate(BaseModel):
    course_id: int
    user_id: int