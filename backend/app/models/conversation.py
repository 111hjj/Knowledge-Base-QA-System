from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Conversation(Base):
    __tablename__ = 'conversations'

    id = Column(Integer, primary_key=True, autoincrement=True)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    source_document = Column(Text)
    feedback = Column(Integer, default=0)
    rating = Column(Integer, nullable=True)
    feedback_text = Column(Text, nullable=True)
    model_type = Column(String(50), default='openai')
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    status = Column(String(20), default='pending', nullable=False, index=True)

    def to_dict(self):
        return {
            'id': self.id,
            'question': self.question,
            'answer': self.answer,
            'source_document': self.source_document,
            'feedback': self.feedback_text if self.feedback_text else self.feedback,
            'feedback_text': self.feedback_text,
            'rating': self.rating,
            'model_type': self.model_type,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f'<Conversation {self.id}>'
