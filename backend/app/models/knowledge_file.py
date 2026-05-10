from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean
from datetime import datetime
from app.database import Base


class KnowledgeFile(Base):
    __tablename__ = 'knowledge_files'

    id = Column(Integer, primary_key=True, autoincrement=True)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)
    file_type = Column(String(50), nullable=False)
    status = Column(String(50), default='uploaded', nullable=False)
    vector_stored = Column(Boolean, default=False, nullable=False)
    uploaded_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    processed_at = Column(DateTime)
    chunk_count = Column(Integer, default=0)
    metadata_info = Column(Text)

    def to_dict(self):
        return {
            'id': self.id,
            'filename': self.filename,
            'file_path': self.file_path,
            'file_size': self.file_size,
            'file_type': self.file_type,
            'status': self.status,
            'vector_stored': self.vector_stored,
            'uploaded_at': self.uploaded_at.isoformat() if self.uploaded_at else None,
            'processed_at': self.processed_at.isoformat() if self.processed_at else None,
            'chunk_count': self.chunk_count,
            'metadata_info': self.metadata_info
        }

    def __repr__(self):
        return f'<KnowledgeFile {self.filename} - Status: {self.status}>'
