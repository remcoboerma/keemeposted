from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from app.models.database import Base
from datetime import datetime

class Thread(Base):
    __tablename__ = "threads"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    instruction = Column(Text)
    openai_url = Column(String)
    openai_key = Column(String)
    openai_model = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="threads")
    sources = relationship("Source", back_populates="thread")
    contents = relationship("Content", back_populates="thread")
    outputs = relationship("Output", back_populates="thread")

class Source(Base):
    __tablename__ = "sources"
    
    id = Column(Integer, primary_key=True, index=True)
    thread_id = Column(Integer, ForeignKey("threads.id"))
    name = Column(String)
    type = Column(String)  # rss, search, webhook
    url = Column(String)
    query = Column(String)  # for search type
    interval_minutes = Column(Integer, default=60)
    is_active = Column(Boolean, default=True)
    last_checked = Column(DateTime)
    consecutive_failures = Column(Integer, default=0)
    last_error = Column(String)
    next_check = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    thread = relationship("Thread", back_populates="sources")
    contents = relationship("Content", back_populates="source")

class Output(Base):
    __tablename__ = "outputs"
    
    id = Column(Integer, primary_key=True, index=True)
    thread_id = Column(Integer, ForeignKey("threads.id"))
    content = Column(Text)
    generated_at = Column(DateTime, default=datetime.utcnow)
    is_shared = Column(Boolean, default=False)
    
    # Relationships
    thread = relationship("Thread", back_populates="outputs")
