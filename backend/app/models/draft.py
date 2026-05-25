from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.db import Base


class Draft(Base):
    __tablename__ = "drafts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    email_id = Column(Integer, ForeignKey("emails.id", ondelete="CASCADE"), nullable=False)
    
    gmail_draft_id = Column(String(255), unique=True, index=True, nullable=True)
    draft_content = Column(Text, nullable=True)
    confidence_score = Column(Float, default=0.0)
    
    # Status can be: 'pending', 'sent', 'edited', 'deleted'
    status = Column(String(50), default="pending", index=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="drafts")
    email = relationship("Email", back_populates="draft")
    feedbacks = relationship("Feedback", back_populates="draft", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Draft id={self.id} status={self.status} confidence={self.confidence_score}>"
