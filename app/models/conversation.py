"""
Conversation and Message models for chat functionality
"""

from sqlalchemy import Column, String, Text, ForeignKey, Integer, Enum, Boolean
from sqlalchemy.orm import relationship
from .base import BaseModel
import enum

class MessageRole(enum.Enum):
    """Message role enumeration"""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"

class Conversation(BaseModel):
    """Conversation model for organizing chat sessions"""
    
    __tablename__ = "conversations"
    
    title = Column(String(200), nullable=False)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    agent_type = Column(String(50), nullable=False)  # conversational, task, autonomous
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Conversation(id={self.id}, title='{self.title}', user_id={self.user_id})>"

class Message(BaseModel):
    """Message model for individual chat messages"""
    
    __tablename__ = "messages"
    
    conversation_id = Column(String(36), ForeignKey("conversations.id"), nullable=False)
    role = Column(Enum(MessageRole), nullable=False)
    content = Column(Text, nullable=False)
    tokens_used = Column(Integer, nullable=True)
    model_used = Column(String(100), nullable=True)
    metadata = Column(Text, nullable=True)  # JSON string for additional data
    
    # Relationships
    conversation = relationship("Conversation", back_populates="messages")
    
    def __repr__(self):
        return f"<Message(id={self.id}, role={self.role.value}, conversation_id={self.conversation_id})>"

