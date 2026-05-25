from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.db import Base


class Email(Base):
    __tablename__ = "emails"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    gmail_message_id = Column(String(255), unique=True, index=True, nullable=True)
    thread_id = Column(String(255), index=True, nullable=True)
    
    sender_email = Column(String(255), index=True, nullable=True)
    sender_name = Column(String(255), nullable=True)
    subject = Column(Text, nullable=True)
    body = Column(Text, nullable=True)
    
    received_at = Column(DateTime(timezone=True), nullable=True)
    is_spam = Column(Boolean, default=False)
    processed = Column(Boolean, default=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="emails")
    draft = relationship("Draft", uselist=False, back_populates="email", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Email {self.sender_email} -> {self.subject[:30]}...>"
