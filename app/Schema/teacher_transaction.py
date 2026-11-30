from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class TeacherTransactionOut(BaseModel):
    id: int
    teacher_id: int
    course_id: int
    order_item_id: int
    payment_id: int
    contract_id: int
    sale_amount: Decimal
    share_percent: Decimal
    teacher_amount: Decimal
    is_settled: bool
    settled_at: datetime | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TeacherTransactionCreate(BaseModel):
    teacher_id: int
    course_id: int
    order_item_id: int
    payment_id: int
    contract_id: int
    sale_amount: Decimal
    share_percent: Decimal
    teacher_amount: Decimal
    created_at: datetime
