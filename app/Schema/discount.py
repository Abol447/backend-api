from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field



class DiscountCreate(BaseModel):
    percent: Decimal = Field(
        ...,
        gt=0,
        le=100
    )

    expire_at: datetime

   

class DiscountUpdate(BaseModel):
    percent: Decimal | None = Field(
        default=None,
        gt=0,
        le=100
    )

    expire_at: datetime | None = None
    


class discount_coupon_out(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    percent : Decimal 
    expire_at: datetime
    
    


class DiscountResponse(BaseModel):
    id: int

    percent: Decimal

    created_at: datetime

    



    class Config:
        from_attributes = True