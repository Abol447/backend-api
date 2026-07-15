from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship

from app.core.database import Base


class DiscountCourse(Base):

    __tablename__ = "discount_courses"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    discount_id = Column(
        Integer,
        ForeignKey("discounts.id", ondelete="CASCADE"),
        nullable=False
    )

    course_id = Column(
        Integer,
        ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False
    )


    discount = relationship(
        "Discount",
        back_populates="courses"
    )

    course = relationship(
        "Course",
        back_populates="discounts"
    )