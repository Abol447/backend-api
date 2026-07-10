from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class CartCourse(Base):
    __tablename__ = "cart_courses"


    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True,
    )


    cart_id: Mapped[int] = mapped_column(
        ForeignKey("cart.id", ondelete="CASCADE"),
        nullable=False,
    )


    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
    )


    cart = relationship(
        "Cart",
        back_populates="cart_courses",
    )


    course = relationship(
        "Course",
        back_populates="cart_items",
    )