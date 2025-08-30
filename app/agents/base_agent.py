"""
Base agent class defining the interface for all AI agents
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from pydantic import BaseModel
import logging
import json

logger = logging.getLogger(__name__)

class AgentResponse(BaseModel):
    """Standard response format for agent interactions"""
    
    content: str
    metadata: Optional[Dict[str, Any]] = None
    tokens_used: Optional[int] = None
    model_used: Optional[str] = None
    success: bool = True
    error_message: Optional[str] = None

class BaseAgent(ABC):
    """Base class for all AI agents"""
    
    def __init__(self, agent_id: str, name: str, agent_type: str, **kwargs):
        self.agent_id = agent_id
        self.name = name
        self.agent_type = agent_type
        self.config = kwargs.get('config', {})
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        
        # Initialize agent state
        self.is_active = True
        self.session_data = {}
        self.conversation_history = []
        
        self.logger.info(f"Initialized {self.agent_type} agent: {self.name}")
    
    @abstractmethod
    async def process_message(self, message: str, context: Optional[Dict[str, Any]] = None) -> AgentResponse:
        """Process a user message and return a response"""
        pass
    
    @abstractmethod
    async def initialize(self) -> bool:
        """Initialize the agent with necessary resources"""
        pass
    
    @abstractmethod
    async def cleanup(self) -> bool:
        """Clean up agent resources"""
        pass
    
    def add_to_history(self, role: str, content: str, metadata: Optional[Dict[str, Any]] = None):
        """Add a message to the conversation history"""
        message = {
            "role": role,
            "content": content,
            "timestamp": self._get_timestamp(),
            "metadata": metadata or {}
        }
        self.conversation_history.append(message)
        
        # Keep history within limits
        max_history = self.config.get('max_history', 100)
        if len(self.conversation_history) > max_history:
            self.conversation_history = self.conversation_history[-max_history:]
    
    def get_context(self) -> Dict[str, Any]:
        """Get current agent context"""
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "type": self.agent_type,
            "is_active": self.is_active,
            "session_data": self.session_data,
            "conversation_length": len(self.conversation_history)
        }
    
    def update_session_data(self, key: str, value: Any):
        """Update session-specific data"""
        self.session_data[key] = value
        self.logger.debug(f"Updated session data: {key} = {value}")
    
    def get_session_data(self, key: str, default: Any = None) -> Any:
        """Get session-specific data"""
        return self.session_data.get(key, default)
    
    def _get_timestamp(self) -> str:
        """Get current timestamp string"""
        from datetime import datetime
        return datetime.utcnow().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert agent to dictionary representation"""
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "type": self.agent_type,
            "is_active": self.is_active,
            "config": self.config,
            "session_data": self.session_data,
            "conversation_length": len(self.conversation_history)
        }
    
    def __repr__(self):
        return f"<{self.__class__.__name__}(id={self.agent_id}, name='{self.name}', type='{self.agent_type}')>"

