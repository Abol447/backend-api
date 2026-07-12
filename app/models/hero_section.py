from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    Text,
)
from sqlalchemy.sql import func
from app.core.database import Base


class HeroSection(Base):
    __tablename__ = "hero_sections"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String(255), nullable=False)

    subtitle = Column(String(255), nullable=True)

    description = Column(Text, nullable=True)

    image = Column(String(500), nullable=False)

    primary_button_text = Column(String(100), nullable=True)

    primary_button_link = Column(String(255), nullable=True)

    secondary_button_text = Column(String(100), nullable=True)

    secondary_button_link = Column(String(255), nullable=True)

    is_active = Column(Boolean, default=True)

    created_at = Column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    updated_at = Column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )