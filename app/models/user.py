from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
from datetime import datetime

class User(Base):
    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    role = relationship(
    "Role",
    back_populates="users"
    )

    role_id = Column(
        Integer,
        ForeignKey("roles.id"),
        nullable=True
    )

    avatar = Column(
        String(255),
        nullable=True    
    )

    username = Column(
        String(50),
        nullable=True,
        unique=True
    )

    phone_verified = Column(Boolean, default=False)

    password_hash = Column(
        String(255),
        nullable=True
    )
    refresh_token = Column(
        String(500) ,
        nullable=True
    )

    created_at = Column(
        DateTime,
        nullable=False,
        default= datetime.utcnow
    )

    phone_number = Column(
    String(15),
    unique=True,
    nullable=False,
    index=True
    )
    updated_at = Column(
        DateTime,
        onupdate=func.now()
    )

    is_active = Column(
        Boolean,
        nullable=False,
        default=True
    )
    
    student_profile = relationship(
    "StudentProfile",
    back_populates="user",
    uselist=False
    )
    
    teacher_profile = relationship(
        "TeacherProfile",
        back_populates="user",
        uselist=False
    )
    reviews = relationship(
        "CourseReview",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    course_accesses = relationship(
        "CourseAccess",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    cart = relationship("Cart", back_populates="user")

    payments = relationship ("Payment" , back_populates= "user")

    email = Column(String(255), unique=True, nullable=True)

    is_email_verified = Column(
        Boolean,
        default=False,
        nullable=False
    )

    email_verified_at = Column(
        DateTime,
        nullable=True
    )

    wishlists = relationship(
        "Wishlist",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    coupons = relationship(
    "Coupon",
    back_populates="user"
    )

    coupon_usages = relationship(
    "CouponUsage",
    back_populates="user"
    )

    otp_codes =  relationship(
        "OtpCode" , 
        back_populates= "user"
    )