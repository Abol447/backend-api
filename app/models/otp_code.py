from datetime import datetime
from sqlalchemy.orm import relationship
from sqlalchemy import (
    Column,
    Enum,
    ForeignKey,
    Integer,
    String,
    Boolean,
    DateTime
)

from app.core.database import Base
from app.Schema.otp import OtpPurpose

class OtpCode(Base):
    __tablename__ = "otp_codes"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    phone_number = Column(
        String(15),
        nullable=True,
        index=True
    )

    email = Column(
        String(100), 
        nullable= True , 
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
    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True
    )
    purpose = Column(
        Enum(OtpPurpose),
        nullable=False
    )

    user = relationship(
        "User",
        back_populates="otp_codes"
    )