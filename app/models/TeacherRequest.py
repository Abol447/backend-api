from enum import Enum
from sqlalchemy import Column, Integer, ForeignKey, Text, DateTime
from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime


class RequestType(str, Enum):
    PUBLISH_COURSE = "publish_course"
    EDIT_COURSE = "edit_course"
    DELETE_COURSE = "delete_course"
    OTHER = "other"
    VERIFY_TEACHER = "verify_teacher"


class RequestStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class TeacherRequest(Base):
    __tablename__ = "teacher_requests"

    id = Column(Integer, primary_key=True, index=True)

    teacher_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    course_id = Column(Integer, ForeignKey("courses.id"), nullable=True)
    course = relationship("Course")

    request_type = Column(SQLAlchemyEnum(RequestType), nullable=False)

    request_message = Column(Text, nullable=True)

    status = Column(
        SQLAlchemyEnum(RequestStatus), default=RequestStatus.PENDING, nullable=False
    )

    created_at = Column(DateTime, default=datetime.utcnow)

    reviewed_at = Column(DateTime, nullable=True)

    reviewed_by = Column(Integer, ForeignKey("users.id"), nullable=True)

    admin_message = Column(Text, nullable=True)
