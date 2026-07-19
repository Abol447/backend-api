from sqlalchemy import (
    Column,
    Integer,
    ForeignKey,
    Enum,
    String,
    DECIMAL,
    DateTime
)
from datetime import datetime
from sqlalchemy.orm import relationship

from app.core.database import Base
from app.Schema.payment import PaymentStatus


class Payment(Base):
    __tablename__ = "payments"

    id = Column(
    Integer,
    primary_key=True,
    index=True
    )
    
    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    cart_id = Column(
        Integer,
        ForeignKey("cart.id"),
        nullable=False,
    )

    coupon_id = Column(
        Integer,
        ForeignKey("coupons.id"),
        nullable=True
    )

    original_amount = Column(
        DECIMAL(10, 2),
        nullable=False
    )

    discount_amount = Column(
        DECIMAL(10, 2),
        nullable=False,
        default=0
    )

    amount = Column(
        DECIMAL(10, 2),
        nullable=False
    )

    status = Column(
        Enum(PaymentStatus),
        default=PaymentStatus.PENDING,
        nullable=False
    )

    transaction_id = Column(
        String(255),
        nullable=True
    )

    payment_method = Column(
        String(50),
        nullable=True
    )
    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )
    user = relationship(
        "User",
        back_populates="payments"
    )

    cart = relationship(
        "Cart",
        back_populates="payments"
    )

    coupon = relationship(
        "Coupon",
        back_populates="payments"
    )

    