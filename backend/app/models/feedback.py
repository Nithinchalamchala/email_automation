from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.db import Base


class Feedback(Base):
    __tablename__ = "feedback"

    id = Column(Integer, primary_key=True, index=True)
    draft_id = Column(Integer, ForeignKey("drafts.id", ondelete="CASCADE"), nullable=False)
    
    # action can be: 'sent_as_is', 'edited', 'deleted', 'ignored'
    action = Column(String(50), nullable=False, index=True)
    edit_diff = Column(Text, nullable=True)  # Store textual differences/corrections for learning
    time_to_action = Column(Integer, nullable=True)  # Seconds or minutes to action
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    draft = relationship("Draft", back_populates="feedbacks")

    def __repr__(self):
        return f"<Feedback id={self.id} action={self.action} draft_id={self.draft_id}>"
