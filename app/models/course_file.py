from app.core.database import Base
from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey
from datetime import datetime
from sqlalchemy.orm import relationship


class CourseFile(Base):
    __tablename__ = "course_files"

    id = Column(Integer, primary_key=True, index=True)
    lesson_id = Column(Integer, ForeignKey("lessons.id"), nullable=False)
    file_url = Column(String(255))
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    course = relationship("Course", back_populates="files")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    lesson = relationship("Lesson", back_populates="course_file")
