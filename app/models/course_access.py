from datetime import datetime
from enum import Enum

from sqlalchemy import DateTime, Enum as SqlEnum, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class AccessType(str, Enum):
    PURCHASE = "purchase"
    GIFT = "gift"
    ADMIN = "admin"
    FREE = "free"


class CourseAccess(Base):
    __tablename__ = "course_access"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True,
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
    )

    access_type: Mapped[AccessType] = mapped_column(
        SqlEnum(AccessType),
        nullable=False,
        default=AccessType.PURCHASE,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
    )

    user = relationship(
        "User",
        back_populates="course_accesses",
    )

    course = relationship(
        "Course",
        back_populates="course_accesses",
    )
