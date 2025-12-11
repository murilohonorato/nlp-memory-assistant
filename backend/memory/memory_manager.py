"""Memory Manager for dynamic memory creation and management."""

from typing import Optional

from .memory_store import memory_store
from ..llm.llm_manager import llm_manager


class MemoryManager:
    """
    Manages the dynamic creation and retrieval of memories.
    Uses LLM to decide when to create new memories.
    """
    
    def __init__(self):
        """Initialize the memory manager."""
        self.store = memory_store
        self.llm = llm_manager
    
    def process_message(self, user_message: str) -> dict:
        """
        Process a user message and decide if it should become a memory.
        
        Args:
            user_message: The user's message
            
        Returns:
            Dict with:
                - saved: bool indicating if a memory was saved
                - memory: the saved memory dict if saved, None otherwise
                - reason: explanation for the decision
        """
        # Ask LLM if this should be a memory
        decision = self.llm.should_create_memory(user_message)
        
        result = {
            "saved": False,
            "memory": None,
            "reason": decision.get("reason", "")
        }
        
        if decision.get("should_save") and decision.get("memory_text"):
            # Check for duplicate/similar memories
            existing = self.store.search(decision["memory_text"], top_k=1)
            if existing and existing[0].get("similarity", 0) > 0.85:
                result["reason"] = "Memória similar já existe"
                return result
            
            # Create the memory
            memory = self.store.add_memory(
                text=decision["memory_text"],
                source="user"
            )
            
            result["saved"] = True
            result["memory"] = memory
        
        return result
    
    def get_relevant_memories(self, query: str) -> list[dict]:
        """
        Get memories relevant to a query.
        
        Args:
            query: The search query
            
        Returns:
            List of relevant memories with similarity scores
        """
        return self.store.search(query)
    
    def add_memory_directly(self, text: str, source: str = "manual") -> dict:
        """
        Add a memory directly without LLM decision.
        
        Args:
            text: The memory text
            source: Source identifier
            
        Returns:
            The created memory dict
        """
        return self.store.add_memory(text, source)
    
    def get_all_memories(self) -> list[dict]:
        """Get all stored memories."""
        return self.store.get_all()
    
    def delete_memory(self, memory_id: str) -> bool:
        """Delete a memory by ID."""
        return self.store.delete_memory(memory_id)
    
    def clear_all_memories(self) -> None:
        """Clear all memories."""
        self.store.clear_all()


# Global instance
memory_manager = MemoryManager()
