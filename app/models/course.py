from sqlalchemy import (
    Column,
    DateTime,
    Integer,
    String,
    Text,
    Boolean,
    DECIMAL,
    Enum,
    ForeignKey
)
from datetime import datetime
from sqlalchemy.orm import relationship

from app.core.database import Base

import enum


class CourseStatus(str, enum.Enum):
    draft = "draft"
    published = "published"
    archived = "archived"


class CourseLevel(str, enum.Enum):
    beginner = "beginner"
    intermediate = "intermediate"
    advanced = "advanced"  

class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String(100), nullable=False)

    description = Column(Text, nullable=True)

    teacher_id = Column(
        Integer,
        ForeignKey("teacher_profiles.id"),
        nullable=False
    )

    category_id = Column(
        Integer,
        ForeignKey("categories.id"),
        nullable=True
    )

    course_level = Column(
        Enum(CourseLevel),
        default=CourseLevel.beginner,
        nullable=False
    )

    prerequisites = Column(Text, nullable=True)

    price = Column(DECIMAL(10, 2), nullable=False, default=0)

    banner = Column(String(255), nullable=True)

    trailer_url = Column(String(255), nullable=True)

    is_free = Column(Boolean, default=False)

    created_at = Column(
        DateTime,
        default=datetime.now
    )

    slug = Column(
        String(255),
        nullable=False,
        index=True
    )

    updated_at = Column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now
    )

    status = Column(
        Enum(CourseStatus),
        default=CourseStatus.draft,
        nullable=False
    )

    course_hour = Column(Integer, default=0)

    teacher = relationship(
        "TeacherProfile",
        back_populates="courses"
    )

    category = relationship(
        "Category",
        back_populates="courses"
    )

    sections = relationship(
        "CourseSection",
        back_populates="course",
        cascade="all, delete-orphan"
    )

    reviews = relationship(
        "CourseReview",
        back_populates="course",
        cascade="all, delete-orphan"
    )

   

    # goals = relationship(
    #     "CourseGoal",
    #     back_populates="course",
    #     cascade="all, delete-orphan"
    # )
    
    files = relationship(
        "CourseFile",
        back_populates= "course"
    )

    cart_items = relationship(
        "CartCourse",
        back_populates="course"
    )

    wishlists = relationship(
        "Wishlist",
        back_populates="course"
    )

    course_accesses = relationship(
        "CourseAccess",
        back_populates="course",
        cascade="all, delete-orphan"
    )

    
    discounts = relationship (
        "DiscountCourse" , 
        back_populates= "course"
    )