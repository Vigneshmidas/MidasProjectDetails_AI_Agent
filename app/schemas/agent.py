"""
Pydantic schemas for agent-related API models
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List

class AgentBase(BaseModel):
    """Base agent schema"""
    
    name: str = Field(..., description="Agent name")
    agent_type: str = Field(..., description="Type of agent")
    description: Optional[str] = Field(None, description="Agent description")
    model_name: str = Field(..., description="AI model to use")

class AgentCreate(AgentBase):
    """Schema for creating a new agent"""
    
    system_prompt: Optional[str] = Field(None, description="System prompt for the agent")
    capabilities: Optional[List[str]] = Field(None, description="List of agent capabilities")
    configuration: Optional[Dict[str, Any]] = Field(None, description="Agent configuration")

class AgentResponse(BaseModel):
    """Schema for agent responses"""
    
    content: str = Field(..., description="Response content")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")
    tokens_used: Optional[int] = Field(None, description="Tokens used in response")
    model_used: Optional[str] = Field(None, description="Model used for response")
    success: bool = Field(True, description="Whether the request was successful")
    error_message: Optional[str] = Field(None, description="Error message if failed")

class MessageRequest(BaseModel):
    """Schema for sending messages to agents"""
    
    message: str = Field(..., description="Message content")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context")

class ConversationStart(BaseModel):
    """Schema for starting a new conversation"""
    
    agent_id: str = Field(..., description="Unique identifier for the agent session")
    agent_name: Optional[str] = Field(None, description="Custom name for the agent")
    model: Optional[str] = Field(None, description="AI model to use")
    config: Optional[Dict[str, Any]] = Field(None, description="Agent configuration")

class AgentStatus(BaseModel):
    """Schema for agent status information"""
    
    agent_id: str = Field(..., description="Agent identifier")
    name: str = Field(..., description="Agent name")
    type: str = Field(..., description="Agent type")
    is_active: bool = Field(..., description="Whether agent is active")
    conversation_length: int = Field(..., description="Number of messages in conversation")

class ConversationHistory(BaseModel):
    """Schema for conversation history"""
    
    agent_id: str = Field(..., description="Agent identifier")
    conversation_history: List[Dict[str, Any]] = Field(..., description="List of conversation messages")
    summary: Dict[str, Any] = Field(..., description="Conversation summary")

class AgentList(BaseModel):
    """Schema for list of active agents"""
    
    active_agents: List[AgentStatus] = Field(..., description="List of active agents")

