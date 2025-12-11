"""Memory Store for FAISS-based semantic search and JSON persistence."""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Optional
import uuid

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from ..utils.config import settings


class MemoryStore:
    """
    Manages memory storage with FAISS for semantic search and JSON for persistence.
    """
    
    def __init__(self):
        """Initialize the memory store with embedding model and FAISS index."""
        self.embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
        self.embedding_dim = self.embedding_model.get_sentence_embedding_dimension()
        
        self.memories: list[dict] = []
        self.index: Optional[faiss.IndexFlatIP] = None
        
        self._load_memories()
        self._build_index()
    
    def _load_memories(self) -> None:
        """Load memories from JSON file."""
        if settings.MEMORIES_FILE.exists():
            with open(settings.MEMORIES_FILE, "r", encoding="utf-8") as f:
                self.memories = json.load(f)
        else:
            self.memories = []
            self._save_memories()
    
    def _save_memories(self) -> None:
        """Save memories to JSON file."""
        with open(settings.MEMORIES_FILE, "w", encoding="utf-8") as f:
            json.dump(self.memories, f, ensure_ascii=False, indent=2)
    
    def _build_index(self) -> None:
        """Build or rebuild the FAISS index from memories."""
        # Create a new index using inner product (cosine similarity with normalized vectors)
        self.index = faiss.IndexFlatIP(self.embedding_dim)
        
        if self.memories:
            # Get embeddings for all memories
            texts = [m["text"] for m in self.memories]
            embeddings = self.embedding_model.encode(texts, normalize_embeddings=True)
            
            # Add to index
            self.index.add(embeddings.astype(np.float32))
    
    def add_memory(self, text: str, source: str = "user") -> dict:
        """
        Add a new memory to the store.
        
        Args:
            text: The memory text content
            source: Source of the memory (e.g., "user", "system")
            
        Returns:
            The created memory dict
        """
        memory = {
            "id": str(uuid.uuid4()),
            "text": text,
            "source": source,
            "created_at": datetime.now().isoformat(),
            "access_count": 0
        }
        
        self.memories.append(memory)
        self._save_memories()
        
        # Add embedding to FAISS index
        embedding = self.embedding_model.encode([text], normalize_embeddings=True)
        self.index.add(embedding.astype(np.float32))
        
        return memory
    
    def search(self, query: str, top_k: int = None) -> list[dict]:
        """
        Search for memories similar to the query.
        
        Args:
            query: The search query
            top_k: Maximum number of results to return
            
        Returns:
            List of memory dicts with similarity scores
        """
        if not self.memories or self.index.ntotal == 0:
            return []
        
        top_k = top_k or settings.MAX_MEMORIES_TO_RETRIEVE
        top_k = min(top_k, len(self.memories))
        
        # Get query embedding
        query_embedding = self.embedding_model.encode([query], normalize_embeddings=True)
        
        # Search in FAISS
        scores, indices = self.index.search(query_embedding.astype(np.float32), top_k)
        
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:  # FAISS returns -1 for empty slots
                continue
            if score < settings.MEMORY_SIMILARITY_THRESHOLD:
                continue
                
            memory = self.memories[idx].copy()
            memory["similarity"] = float(score)
            
            # Update access count
            self.memories[idx]["access_count"] += 1
            
            results.append(memory)
        
        self._save_memories()
        return results
    
    def get_all(self) -> list[dict]:
        """Get all stored memories."""
        return self.memories.copy()
    
    def delete_memory(self, memory_id: str) -> bool:
        """
        Delete a memory by ID.
        
        Args:
            memory_id: The ID of the memory to delete
            
        Returns:
            True if deleted, False if not found
        """
        for i, memory in enumerate(self.memories):
            if memory["id"] == memory_id:
                self.memories.pop(i)
                self._save_memories()
                self._build_index()  # Rebuild index after deletion
                return True
        return False
    
    def clear_all(self) -> None:
        """Clear all memories."""
        self.memories = []
        self._save_memories()
        self._build_index()


# Global instance
memory_store = MemoryStore()
