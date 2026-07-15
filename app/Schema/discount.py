from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field



class DiscountCreate(BaseModel):
    percent: Decimal = Field(
        ...,
        gt=0,
        le=100
    )

    expire_at: datetime

    is_global: bool = False

class DiscountUpdate(BaseModel):
    percent: Decimal | None = Field(
        default=None,
        gt=0,
        le=100
    )

    expire_at: datetime | None = None

    is_global: bool | None = None


class DiscountResponse(BaseModel):
    id: int

    percent: Decimal

    created_at: datetime

    expire_at: datetime

    is_global: bool


    class Config:
        from_attributes = True