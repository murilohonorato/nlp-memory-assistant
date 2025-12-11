"""
NLP Memory Assistant - FastAPI Backend

A conversational assistant with persistent memory using Groq LLM and FAISS.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

from .llm.llm_manager import llm_manager
from .memory.memory_manager import memory_manager


# Pydantic models for request/response
class ChatRequest(BaseModel):
    """Request model for chat endpoint."""
    message: str
    conversation_history: Optional[list[dict]] = None


class ChatResponse(BaseModel):
    """Response model for chat endpoint."""
    response: str
    memories_used: list[dict]
    memory_saved: Optional[dict] = None


class MemoryRequest(BaseModel):
    """Request model for adding memories directly."""
    text: str
    source: Optional[str] = "manual"


class MemoryResponse(BaseModel):
    """Response model for memory operations."""
    success: bool
    memory: Optional[dict] = None
    message: str


# Initialize FastAPI app
app = FastAPI(
    title="NLP Memory Assistant",
    description="Assistente conversacional com memória persistente",
    version="1.0.0"
)

# Add CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "NLP Memory Assistant",
        "memory_count": len(memory_manager.get_all_memories())
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint.
    
    Process a user message:
    1. Retrieve relevant memories
    2. Generate response using LLM with memory context
    3. Decide if the message should become a new memory
    4. Return response with metadata
    """
    try:
        # Get relevant memories for context
        memories = memory_manager.get_relevant_memories(request.message)
        
        # Generate response using LLM
        response = llm_manager.generate_response(
            user_message=request.message,
            memories=memories,
            conversation_history=request.conversation_history
        )
        
        # Check if message should become a memory
        memory_result = memory_manager.process_message(request.message)
        
        return ChatResponse(
            response=response,
            memories_used=memories,
            memory_saved=memory_result.get("memory") if memory_result["saved"] else None
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/memories")
async def get_memories():
    """Get all stored memories."""
    memories = memory_manager.get_all_memories()
    return {
        "count": len(memories),
        "memories": memories
    }


@app.post("/memories", response_model=MemoryResponse)
async def add_memory(request: MemoryRequest):
    """Add a memory directly (manual input)."""
    try:
        memory = memory_manager.add_memory_directly(
            text=request.text,
            source=request.source
        )
        return MemoryResponse(
            success=True,
            memory=memory,
            message="Memória adicionada com sucesso"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/memories/{memory_id}")
async def delete_memory(memory_id: str):
    """Delete a specific memory by ID."""
    success = memory_manager.delete_memory(memory_id)
    if success:
        return {"success": True, "message": "Memória deletada com sucesso"}
    raise HTTPException(status_code=404, detail="Memória não encontrada")


@app.delete("/memories")
async def clear_memories():
    """Clear all memories."""
    memory_manager.clear_all_memories()
    return {"success": True, "message": "Todas as memórias foram deletadas"}
