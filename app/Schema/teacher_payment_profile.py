from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TeacherPaymentProfileWrite(BaseModel):
    account_holder_name: str = Field(min_length=2, max_length=255)
    sheba_number: str = Field(pattern=r"^IR\d{24}$")
    card_number: str | None = Field(default=None, pattern=r"^\d{16}$")
    postal_code: str = Field(pattern=r"^\d{10}$")
    address: str = Field(min_length=5)

    @field_validator("account_holder_name", "address", mode="before")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip() if isinstance(value, str) else value

    @field_validator("sheba_number", mode="before")
    @classmethod
    def normalize_sheba(cls, value: str) -> str:
        return value.replace(" ", "").upper() if isinstance(value, str) else value


class TeacherPaymentProfileAdminUpdate(BaseModel):
    revenue_share_percent: Decimal | None = Field(default=None, ge=0, le=100, decimal_places=2)
    verify_payment_details: bool | None = None


class TeacherPaymentProfileContractCreate(BaseModel):
    revenue_share_percent: Decimal = Field(ge=0, le=100, decimal_places=2)


class TeacherPaymentProfileOut(BaseModel):
    id: int
    teacher_id: int
    revenue_share_percent: Decimal | None
    account_holder_name: str
    sheba_number: str
    card_number: str | None
    postal_code: str
    address: str
    payment_details_verified_at: datetime | None
    start_at: datetime
    end_at: datetime | None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TeacherPaymentProfileCreate(BaseModel):
    teacher_id: int
    revenue_share_percent: Decimal | None = None
    account_holder_name: str
    sheba_number: str
    card_number: str | None = None
    postal_code: str
    address: str
    payment_details_verified_at: datetime | None = None
    start_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True
