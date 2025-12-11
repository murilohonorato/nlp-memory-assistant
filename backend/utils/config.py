"""Configuration settings for the NLP Memory Assistant."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings:
    """Application settings loaded from environment variables."""
    
    # Groq API Configuration
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    
    # Embedding Model Configuration
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    
    # Paths
    BASE_DIR: Path = Path(__file__).parent.parent.parent
    DATA_DIR: Path = BASE_DIR / "backend" / "data"
    MEMORIES_FILE: Path = DATA_DIR / "memories.json"
    FAISS_INDEX_FILE: Path = DATA_DIR / "faiss_index.bin"
    
    # Memory Settings
    MAX_MEMORIES_TO_RETRIEVE: int = 5
    MEMORY_SIMILARITY_THRESHOLD: float = 0.3
    
    def __init__(self):
        """Initialize settings and create necessary directories."""
        self.DATA_DIR.mkdir(parents=True, exist_ok=True)
        
        if not self.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY environment variable is not set!")


settings = Settings()
