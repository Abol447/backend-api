from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, Numeric, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class TeacherTransaction(Base):
    __tablename__ = "teacher_transactions"
    __table_args__ = (
        UniqueConstraint("order_item_id", name="uq_teacher_transactions_order_item"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    teacher_id: Mapped[int] = mapped_column(
        ForeignKey("teacher_profiles.id"), nullable=False, index=True
    )
    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id"), nullable=False, index=True
    )
    order_item_id: Mapped[int] = mapped_column(
        ForeignKey("order_items.id"), nullable=False
    )
    payment_id: Mapped[int] = mapped_column(
        ForeignKey("payments.id"), nullable=False, index=True
    )
    contract_id: Mapped[int] = mapped_column(
        ForeignKey("teacher_payment_profiles.id"), nullable=False
    )
    sale_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    share_percent: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    teacher_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    is_settled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="0")
    settled_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow, index=True
    )
