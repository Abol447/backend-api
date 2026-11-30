from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class TeacherPaymentProfile(Base):
    __tablename__ = "teacher_payment_profiles"
    __table_args__ = (
        CheckConstraint(
            "revenue_share_percent IS NULL OR "
            "(revenue_share_percent >= 0 AND revenue_share_percent <= 100)",
            name="ck_teacher_payment_profiles_share_range",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    teacher_id: Mapped[int] = mapped_column(
        ForeignKey("teacher_profiles.id"), nullable=False, index=True
    )
    revenue_share_percent = mapped_column(Numeric(5, 2), nullable=True)
    account_holder_name: Mapped[str] = mapped_column(String(255), nullable=False)
    sheba_number: Mapped[str] = mapped_column(String(26), nullable=False)
    card_number: Mapped[str | None] = mapped_column(String(16), nullable=True)
    postal_code: Mapped[str] = mapped_column(String(10), nullable=False)
    address: Mapped[str] = mapped_column(Text, nullable=False)
    payment_details_verified_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    start_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    end_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    teacher = relationship("TeacherProfile", back_populates="payment_profiles")
