from sqlalchemy.orm import relationship
from app.core.database import Base
from sqlalchemy import Column, Integer, ForeignKey, Numeric


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)

    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)

    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)

    price = Column(Numeric(18, 2), nullable=False)

    discount_amount = Column(Numeric(18, 2), default=0, nullable=False)

    final_price = Column(Numeric(18, 2), nullable=False)


    course = relationship("Course", lazy="noload")

    @property
    def course_title(self) -> str | None:
        return self.course.title if self.course is not None else None
