from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime
)

from app.core.database import Base


class OtpCode(Base):
    __tablename__ = "otp_codes"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    phone_number = Column(
        String(15),
        nullable=False,
        index=True
    )

    code = Column(
        String(6),
        nullable=False
    )

    is_used = Column(
        Boolean,
        nullable=False,
        default=False
    )

    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow
    )

    expire_time = Column(
        DateTime,
        nullable=False
    )