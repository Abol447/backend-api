from app.core.database import Base
from sqlalchemy import Column, Integer, ForeignKey


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)

    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)

    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)

    price = Column(Integer, nullable=False)

    discount_amount = Column(Integer, default=0, nullable=False)

    final_price = Column(Integer, nullable=False)
