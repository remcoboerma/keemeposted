from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import relationship
from app.models.database import Base
from datetime import datetime
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    name = Column(String)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    openai_url = Column(String, default="https://openrouter.ai/api/v1")
    openai_key = Column(String)
    openai_model = Column(String, default="anthropic/claude-3-haiku")
    notification_email = Column(Boolean, default=True)
    ntfy_topic = Column(String)
    
    # Relationship to threads
    threads = relationship("Thread", back_populates="user")
    
    def verify_password(self, plain_password):
        return pwd_context.verify(plain_password, self.hashed_password)
        
    def set_password(self, password):
        self.hashed_password = pwd_context.hash(password)
