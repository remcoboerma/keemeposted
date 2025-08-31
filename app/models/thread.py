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
    
    # Output settings
    keep_output_days = Column(Integer, default=14)
    include_previous_output = Column(Boolean, default=True)
    
    # Notification settings
    notify_on_output = Column(Boolean, default=True)
    notify_on_error = Column(Boolean, default=True)
    notification_webhook_url = Column(String)
    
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
    webhook_token = Column(String)  # for webhook authentication
    interval_minutes = Column(Integer, default=60)
    is_active = Column(Boolean, default=True)
    last_checked = Column(DateTime)
    consecutive_failures = Column(Integer, default=0)
    last_error = Column(String)
    next_check = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    thread = relationship("Thread", back_populates="sources")
    contents = relationship("Content", back_populates="source")

class Output(Base):
    __tablename__ = "outputs"
    
    id = Column(Integer, primary_key=True, index=True)
    thread_id = Column(Integer, ForeignKey("threads.id"))
    
    # Content in different formats
    title = Column(String)
    content_markdown = Column(Text)
    content_html = Column(Text)
    content_text = Column(Text)
    
    # Metadata
    content_count = Column(Integer, default=0)
    processing_time_seconds = Column(Integer)
    
    # Sharing
    share_token = Column(String, unique=True, index=True)
    is_public = Column(Boolean, default=False)
    
    # User interaction
    is_seen = Column(Boolean, default=False)
    user_feedback = Column(Text)
    
    generated_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    thread = relationship("Thread", back_populates="outputs")
