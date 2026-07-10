from sqlalchemy import Column, Integer, String, Text, ForeignKey, Date
from sqlalchemy.orm import relationship
from app.core.database import Base


class TeacherProfile(Base):
    __tablename__ = "teacher_profiles"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False, index=True)

    email = Column(String(255), nullable=False, unique=True, index=True)

    firstname = Column(String(100), nullable=False)

    lastname = Column(String(100), nullable=False)

    birth_date = Column(Date, nullable=True)

    national_code = Column(String(10), unique=True, nullable=True, index=True)

    bio = Column(Text, nullable=True)

    education = Column(String(255), nullable=True)

    user = relationship("User", back_populates="teacher_profile")
    
    courses = relationship(
        "Course",
        back_populates="teacher"
    )