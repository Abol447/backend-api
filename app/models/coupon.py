from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base


class Coupon(Base):

    __tablename__ = "coupons"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    code = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True
    )

    discount_id = Column(
        Integer,
        ForeignKey(
            "discounts.id",
            ondelete="CASCADE"
        ),
        nullable=False
    )

    user_id = Column(
        Integer,
        ForeignKey(
            "users.id",
            ondelete="CASCADE"
        ),
        nullable=True
    )

    max_usage = Column(
        Integer,
        nullable=False,
        default=1
    )

    used_count = Column(
        Integer,
        nullable=False,
        default=0
    )


    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )


    discount = relationship(
        "Discount",
        back_populates="coupons"
    )


    user = relationship(
        "User",
        back_populates="coupons"
    )


    usages = relationship(
        "CouponUsage",
        back_populates="coupon",
        cascade="all, delete"
    )

    payments = relationship(
        "Payment",
        back_populates= "coupon"
    )