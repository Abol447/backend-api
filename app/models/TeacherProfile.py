from sqlalchemy import Boolean, Column, Integer, String, Text, ForeignKey, Date
from sqlalchemy.orm import relationship
from app.core.database import Base


class TeacherProfile(Base):
    __tablename__ = "teacher_profiles"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer, ForeignKey("users.id"), unique=True, nullable=False, index=True
    )

    national_code = Column(String(10), unique=True, nullable=True, index=True)

    is_verified = Column(Boolean, nullable=False, default=False, server_default="0")

    bio = Column(Text, nullable=True)

    education = Column(String(255), nullable=True)

    user = relationship("User", back_populates="teacher_profile")

    courses = relationship("Course", back_populates="teacher")
