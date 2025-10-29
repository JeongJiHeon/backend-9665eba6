"""User model."""

from sqlalchemy import Column, String, Boolean
from sqlalchemy.orm import relationship

from app.db.base import BaseModel


class User(BaseModel):
    """User model."""
    
    __tablename__ = "users"
    
    email = Column(String(255), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)
    password_hash = Column(String(255), nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    
    # Relationships
    events = relationship(
        "Event",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    calendar_connection = relationship(
        "CalendarConnection",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )
    
    def __repr__(self):
        """String representation."""
        return f"<User(id={self.id}, email={self.email})>"
