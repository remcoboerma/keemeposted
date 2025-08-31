from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from app.models.database import Base
from datetime import datetime

class Content(Base):
    __tablename__ = "contents"
    
    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(Integer, ForeignKey("sources.id"))
    thread_id = Column(Integer, ForeignKey("threads.id"))
    title = Column(String)
    url = Column(String)
    content = Column(Text)
    published_at = Column(DateTime)
    is_processed = Column(Boolean, default=False)
    is_seen = Column(Boolean, default=False)
    hash_identifier = Column(String, unique=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    source = relationship("Source", back_populates="contents")
    thread = relationship("Thread", back_populates="contents")
