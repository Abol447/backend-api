from sqlalchemy import (
    Column,
    Integer,
    ForeignKey,
    DateTime,
    UniqueConstraint
)

from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base


class CouponUsage(Base):

    __tablename__ = "coupon_usages"


    id = Column(
        Integer,
        primary_key=True,
        index=True
    )


    coupon_id = Column(
        Integer,
        ForeignKey(
            "coupons.id",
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
        nullable=False
    )


    used_at = Column(
        DateTime,
        default=datetime.utcnow
    )


    coupon = relationship(
        "Coupon",
        back_populates="usages"
    )


    user = relationship(
        "User",
        back_populates="coupon_usages"
    )


    __table_args__ = (
        UniqueConstraint(
            "coupon_id",
            "user_id",
            name="unique_coupon_user_usage"
        ),
    )