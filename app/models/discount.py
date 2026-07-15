from sqlalchemy import Column, Integer, Numeric, DateTime, Boolean
from datetime import datetime
from sqlalchemy.orm import relationship
from app.core.database import Base


class Discount(Base):
    __tablename__ = "discounts"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    percent = Column(
        Numeric(5, 2),
        nullable=False
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    expire_at = Column(
        DateTime,
        nullable=False
    )

    is_global = Column(
        Boolean,
        default=False,
        nullable=False
    )

    courses = relationship(
        "DiscountCourse" , 
        back_populates= "discount"
    )

