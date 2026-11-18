from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy import (
    Column,
    DateTime,
    Integer,
    String,
    Enum,
    ForeignKey,
)


from app.core.database import Base

from enum import Enum as en


class OrderStatus(str, en):
    PENDING = "pending"
    PAID = "paid"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    transaction_code = Column(String(100), nullable=True, unique=True)

    total_amount = Column(Integer, nullable=False)

    status = Column(Enum(OrderStatus), default=OrderStatus.PENDING, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    paid_at = Column(DateTime, nullable=True)
