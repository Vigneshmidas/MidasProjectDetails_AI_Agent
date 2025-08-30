"""
Conversational agent for chat-based interactions
"""

import asyncio
from typing import Dict, Any, Optional, List
from openai import AsyncOpenAI
from anthropic import AsyncAnthropic
import logging

from .base_agent import BaseAgent, AgentResponse
from app.core.config import settings

logger = logging.getLogger(__name__)

class ConversationalAgent(BaseAgent):
    """Agent specialized in conversational interactions"""
    
    def __init__(self, agent_id: str, name: str, **kwargs):
        super().__init__(agent_id, name, "conversational", **kwargs)
        
        # Initialize AI clients
        self.openai_client = None
        self.anthropic_client = None
        self.current_model = kwargs.get('model', settings.DEFAULT_AGENT_MODEL)
        
        # Conversation settings
        self.max_tokens = kwargs.get('max_tokens', settings.MAX_TOKENS_PER_REQUEST)
        self.temperature = kwargs.get('temperature', 0.7)
        self.system_prompt = kwargs.get('system_prompt', self._get_default_system_prompt())
    
    async def initialize(self) -> bool:
        """Initialize the agent with AI model clients"""
        try:
            if settings.OPENAI_API_KEY:
                self.openai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
                logger.info("OpenAI client initialized")
            
            if settings.ANTHROPIC_API_KEY:
                self.anthropic_client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
                logger.info("Anthropic client initialized")
            
            if not self.openai_client and not self.anthropic_client:
                logger.error("No AI model API keys configured")
                return False
            
            logger.info(f"Conversational agent '{self.name}' initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize conversational agent: {e}")
            return False
    
    async def process_message(self, message: str, context: Optional[Dict[str, Any]] = None) -> AgentResponse:
        """Process a user message and generate a conversational response"""
        try:
            # Add user message to history
            self.add_to_history("user", message, context)
            
            # Prepare conversation context
            conversation_context = self._prepare_conversation_context()
            
            # Generate response using appropriate model
            if self.current_model.startswith("gpt") and self.openai_client:
                response = await self._generate_openai_response(conversation_context)
            elif self.current_model.startswith("claude") and self.anthropic_client:
                response = await self._generate_anthropic_response(conversation_context)
            else:
                # Fallback to available model
                if self.openai_client:
                    response = await self._generate_openai_response(conversation_context)
                elif self.anthropic_client:
                    response = await self._generate_anthropic_response(conversation_context)
                else:
                    return AgentResponse(
                        content="I'm sorry, but I'm currently unable to process your request. Please check the configuration.",
                        success=False,
                        error_message="No AI model clients available"
                    )
            
            # Add assistant response to history
            self.add_to_history("assistant", response.content, response.metadata)
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            return AgentResponse(
                content="I encountered an error while processing your message. Please try again.",
                success=False,
                error_message=str(e)
            )
    
    async def _generate_openai_response(self, conversation_context: List[Dict[str, str]]) -> AgentResponse:
        """Generate response using OpenAI API"""
        try:
            response = await self.openai_client.chat.completions.create(
                model=self.current_model,
                messages=conversation_context,
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            content = response.choices[0].message.content
            tokens_used = response.usage.total_tokens if response.usage else None
            
            return AgentResponse(
                content=content,
                tokens_used=tokens_used,
                model_used=self.current_model,
                metadata={"provider": "openai"}
            )
            
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            raise
    
    async def _generate_anthropic_response(self, conversation_context: List[Dict[str, str]]) -> AgentResponse:
        """Generate response using Anthropic API"""
        try:
            # Convert conversation context to Anthropic format
            messages = []
            for msg in conversation_context[1:]:  # Skip system message
                if msg["role"] == "user":
                    messages.append({"role": "user", "content": msg["content"]})
                elif msg["role"] == "assistant":
                    messages.append({"role": "assistant", "content": msg["content"]})
            
            response = await self.anthropic_client.messages.create(
                model=self.current_model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                system=self.system_prompt,
                messages=messages
            )
            
            content = response.content[0].text
            tokens_used = response.usage.input_tokens + response.usage.output_tokens if response.usage else None
            
            return AgentResponse(
                content=content,
                tokens_used=tokens_used,
                model_used=self.current_model,
                metadata={"provider": "anthropic"}
            )
            
        except Exception as e:
            logger.error(f"Anthropic API error: {e}")
            raise
    
    def _prepare_conversation_context(self) -> List[Dict[str, str]]:
        """Prepare conversation context for AI model"""
        context = [{"role": "system", "content": self.system_prompt}]
        
        # Add recent conversation history
        max_context_messages = self.config.get('max_context_messages', 10)
        recent_messages = self.conversation_history[-max_context_messages:]
        
        for msg in recent_messages:
            if msg["role"] in ["user", "assistant"]:
                context.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })
        
        return context
    
    def _get_default_system_prompt(self) -> str:
        """Get default system prompt for conversational agent"""
        return """You are a helpful, friendly, and knowledgeable AI assistant. You aim to provide accurate, helpful, and engaging responses to user questions and requests. 

Key guidelines:
- Be conversational and natural in your responses
- Provide accurate and helpful information
- Ask clarifying questions when needed
- Be respectful and professional
- Admit when you don't know something
- Keep responses concise but informative

Your goal is to have a natural, helpful conversation with the user."""
    
    async def cleanup(self) -> bool:
        """Clean up agent resources"""
        try:
            # Close API clients
            if self.openai_client:
                await self.openai_client.close()
            if self.anthropic_client:
                await self.anthropic_client.close()
            
            logger.info(f"Conversational agent '{self.name}' cleaned up successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error cleaning up conversational agent: {e}")
            return False
    
    def update_system_prompt(self, new_prompt: str):
        """Update the system prompt for the agent"""
        self.system_prompt = new_prompt
        logger.info(f"Updated system prompt for agent '{self.name}'")
    
    def get_conversation_summary(self) -> Dict[str, Any]:
        """Get a summary of the current conversation"""
        return {
            "total_messages": len(self.conversation_history),
            "user_messages": len([m for m in self.conversation_history if m["role"] == "user"]),
            "assistant_messages": len([m for m in self.conversation_history if m["role"] == "assistant"]),
            "current_model": self.current_model,
            "system_prompt": self.system_prompt
        }

