from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CartCreate(BaseModel):
    user_id: int


class CartUpdate(BaseModel):
    user_id: int | None = None


class CartResponse(BaseModel):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)