from sqlalchemy import Column , Integer , ForeignKey , String , DateTime 
from datetime import datetime
from app.core.database import Base
from sqlalchemy.orm import relationship

class StudentProfile(Base):
    __tablename__ = "student_profiles"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=False
    )

    name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)

    birthday = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        onupdate=datetime.utcnow
    )

    user = relationship("User", back_populates="student_profile")