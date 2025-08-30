"""
API endpoints for AI agent management and interactions
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from fastapi.responses import StreamingResponse
from typing import List, Optional, Dict, Any
import json
import logging

from app.agents.conversational_agent import ConversationalAgent
from app.core.config import settings
from app.schemas.agent import (
    AgentCreate, 
    AgentResponse, 
    MessageRequest, 
    ConversationStart
)

logger = logging.getLogger(__name__)
router = APIRouter()

# In-memory agent storage (in production, use database)
active_agents: Dict[str, ConversationalAgent] = {}

@router.post("/conversational", response_model=AgentResponse)
async def start_conversation(
    request: ConversationStart,
    background_tasks: BackgroundTasks
):
    """Start a new conversation with a conversational agent"""
    try:
        # Create new agent instance
        agent = ConversationalAgent(
            agent_id=request.agent_id,
            name=request.agent_name or "Conversational Agent",
            model=request.model or settings.DEFAULT_AGENT_MODEL,
            config=request.config or {}
        )
        
        # Initialize agent
        if not await agent.initialize():
            raise HTTPException(status_code=500, detail="Failed to initialize agent")
        
        # Store agent
        active_agents[request.agent_id] = agent
        
        # Add cleanup task
        background_tasks.add_task(cleanup_agent, request.agent_id)
        
        return AgentResponse(
            content=f"Hello! I'm {agent.name}. How can I help you today?",
            metadata={"agent_id": request.agent_id, "agent_type": "conversational"}
        )
        
    except Exception as e:
        logger.error(f"Error starting conversation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/conversational/{agent_id}/message")
async def send_message(
    agent_id: str,
    request: MessageRequest
):
    """Send a message to an active agent"""
    try:
        if agent_id not in active_agents:
            raise HTTPException(status_code=404, detail="Agent not found or inactive")
        
        agent = active_agents[agent_id]
        
        # Process message
        response = await agent.process_message(
            message=request.message,
            context=request.context
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Error processing message: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/conversational/{agent_id}/history")
async def get_conversation_history(agent_id: str):
    """Get conversation history for an agent"""
    try:
        if agent_id not in active_agents:
            raise HTTPException(status_code=404, detail="Agent not found or inactive")
        
        agent = active_agents[agent_id]
        return {
            "agent_id": agent_id,
            "conversation_history": agent.conversation_history,
            "summary": agent.get_conversation_summary()
        }
        
    except Exception as e:
        logger.error(f"Error getting conversation history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/conversational/{agent_id}")
async def end_conversation(agent_id: str):
    """End a conversation and cleanup agent"""
    try:
        if agent_id not in active_agents:
            raise HTTPException(status_code=404, detail="Agent not found")
        
        agent = active_agents[agent_id]
        await agent.cleanup()
        
        del active_agents[agent_id]
        
        return {"message": "Conversation ended successfully"}
        
    except Exception as e:
        logger.error(f"Error ending conversation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/active")
async def get_active_agents():
    """Get list of all active agents"""
    return {
        "active_agents": [
            {
                "agent_id": agent_id,
                "name": agent.name,
                "type": agent.agent_type,
                "conversation_length": len(agent.conversation_history)
            }
            for agent_id, agent in active_agents.items()
        ]
    }

@router.post("/conversational/{agent_id}/stream")
async def stream_conversation(
    agent_id: str,
    request: MessageRequest
):
    """Stream conversation response from agent"""
    try:
        if agent_id not in active_agents:
            raise HTTPException(status_code=404, detail="Agent not found or inactive")
        
        agent = active_agents[agent_id]
        
        # For streaming, we'll simulate it with the current implementation
        # In a real implementation, you'd use streaming responses from the AI models
        response = await agent.process_message(
            message=request.message,
            context=request.context
        )
        
        # Simulate streaming by yielding chunks
        def generate_stream():
            content = response.content
            chunk_size = 50
            
            for i in range(0, len(content), chunk_size):
                chunk = content[i:i + chunk_size]
                yield f"data: {json.dumps({'chunk': chunk, 'done': False})}\n\n"
            
            yield f"data: {json.dumps({'chunk': '', 'done': True, 'metadata': response.metadata})}\n\n"
        
        return StreamingResponse(
            generate_stream(),
            media_type="text/plain"
        )
        
    except Exception as e:
        logger.error(f"Error streaming conversation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def cleanup_agent(agent_id: str):
    """Background task to cleanup inactive agents"""
    try:
        # In a real implementation, you'd implement agent timeout logic
        # For now, this is a placeholder
        logger.info(f"Cleanup task scheduled for agent {agent_id}")
    except Exception as e:
        logger.error(f"Error in cleanup task: {e}")

