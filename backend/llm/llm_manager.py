"""LLM Manager for Groq API integration."""

import json
import re
from typing import Optional

from groq import Groq

from ..utils.config import settings
from .prompts import SYSTEM_PROMPT, CONTEXT_PROMPT, MEMORY_DECISION_PROMPT


class LLMManager:
    """Manages interactions with the Groq LLM API."""
    
    def __init__(self):
        """Initialize the Groq client."""
        self.client = Groq(api_key=settings.GROQ_API_KEY)
        self.model = settings.GROQ_MODEL
    
    def generate_response(
        self, 
        user_message: str, 
        memories: list[dict] = None,
        conversation_history: list[dict] = None
    ) -> str:
        """
        Generate a response using the LLM with context from memories.
        
        Args:
            user_message: The current user message
            memories: List of relevant memories to include as context
            conversation_history: Previous messages in the conversation
            
        Returns:
            The generated response text
        """
        messages = []
        
        # Build system prompt with memories context
        system_content = SYSTEM_PROMPT
        if memories:
            memory_texts = [f"- {m['text']}" for m in memories]
            context = CONTEXT_PROMPT.format(memories="\n".join(memory_texts))
            system_content = f"{SYSTEM_PROMPT}\n\n{context}"
        
        messages.append({
            "role": "system",
            "content": system_content
        })
        
        # Add conversation history if provided
        if conversation_history:
            for msg in conversation_history[-10:]:  # Keep last 10 messages
                messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })
        
        # Add current user message
        messages.append({
            "role": "user",
            "content": user_message
        })
        
        # Call Groq API
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.7,
            max_tokens=1024
        )
        
        return response.choices[0].message.content
    
    def should_create_memory(self, user_message: str) -> dict:
        """
        Decide if a user message should be saved as a memory.
        
        Args:
            user_message: The user's message to analyze
            
        Returns:
            Dict with keys: should_save (bool), memory_text (str or None), reason (str)
        """
        messages = [
            {
                "role": "system",
                "content": "Você é um analisador de mensagens. Responda apenas com JSON válido."
            },
            {
                "role": "user",
                "content": MEMORY_DECISION_PROMPT.format(message=user_message)
            }
        ]
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.3,
            max_tokens=256
        )
        
        response_text = response.choices[0].message.content.strip()
        
        # Try to extract JSON from response
        try:
            # Try direct parsing first
            result = json.loads(response_text)
        except json.JSONDecodeError:
            # Try to find JSON in the response
            json_match = re.search(r'\{[^}]+\}', response_text)
            if json_match:
                try:
                    result = json.loads(json_match.group())
                except json.JSONDecodeError:
                    result = {"should_save": False, "memory_text": None, "reason": "Failed to parse LLM response"}
            else:
                result = {"should_save": False, "memory_text": None, "reason": "No JSON in LLM response"}
        
        return result


# Global instance
llm_manager = LLMManager()
