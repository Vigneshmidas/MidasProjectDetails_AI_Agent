"""
Agent and AgentSession models for AI agent management
"""

from sqlalchemy import Column, String, Text, ForeignKey, Boolean, JSON
from sqlalchemy.orm import relationship
from .base import BaseModel

class Agent(BaseModel):
    """Agent model for different types of AI agents"""
    
    __tablename__ = "agents"
    
    name = Column(String(100), nullable=False, unique=True)
    agent_type = Column(String(50), nullable=False)  # conversational, task, autonomous
    description = Column(Text, nullable=True)
    model_name = Column(String(100), nullable=False)  # gpt-4, claude-3, etc.
    system_prompt = Column(Text, nullable=True)
    capabilities = Column(JSON, nullable=True)  # JSON array of capabilities
    is_active = Column(Boolean, default=True, nullable=False)
    configuration = Column(JSON, nullable=True)  # JSON config for agent behavior
    
    # Relationships
    sessions = relationship("AgentSession", back_populates="agent")
    
    def __repr__(self):
        return f"<Agent(id={self.id}, name='{self.name}', type='{self.agent_type}')>"

class AgentSession(BaseModel):
    """AgentSession model for tracking agent usage and state"""
    
    __tablename__ = "agent_sessions"
    
    agent_id = Column(String(36), ForeignKey("agents.id"), nullable=False)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    conversation_id = Column(String(36), ForeignKey("conversations.id"), nullable=True)
    session_data = Column(JSON, nullable=True)  # JSON for session state
    is_active = Column(Boolean, default=True, nullable=False)
    metadata = Column(JSON, nullable=True)  # Additional session metadata
    
    # Relationships
    agent = relationship("Agent", back_populates="sessions")
    user = relationship("User", back_populates="agent_sessions")
    
    def __repr__(self):
        return f"<AgentSession(id={self.id}, agent_id={self.agent_id}, user_id={self.user_id})>"

