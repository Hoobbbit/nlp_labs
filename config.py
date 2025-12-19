import os
from dotenv import load_dotenv
from typing import Optional
from langchain_openai import ChatOpenAI
from qdrant_client import QdrantClient
from langchain_huggingface import HuggingFaceEmbeddings

# Load environment variables
load_dotenv()


class Config:
    """Configuration settings for the application."""
    
    BASE_URL: str = os.getenv("LITELLM_BASE_URL", "")
    API_KEY: str = os.getenv("LITELLM_API_KEY", "")
    MODEL_NAME: str = os.getenv("MODEL_NAME", "qwen3-32b")
    
    # Database settings
    QDRANT_URL: str = os.getenv("QDRANT_URL", "http://localhost:6333")
    COLLECTION_NAME: str = os.getenv("COLLECTION_NAME", "course_materials")
    
    # Agent settings
    MAX_RECURSION_LIMIT: int = int(os.getenv("MAX_RECURSION_LIMIT", "50"))
    SEARCH_MAX_RESULTS: int = int(os.getenv("SEARCH_MAX_RESULTS", "10"))
    
    # Model parameters
    TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.7"))
    MAX_TOKENS: Optional[int] = int(os.getenv("MAX_TOKENS", "2048")) if os.getenv("MAX_TOKENS") else None
    
    @classmethod
    def validate(cls):
        """Validate configuration settings."""
        if not cls.BASE_URL:
            raise ValueError("OPENAI_API_BASE must be set")
        if not cls.MODEL_NAME or cls.MODEL_NAME == "default-model":
            raise ValueError("MODEL_NAME must be set in .env file")
    
    @classmethod
    def get_llm_config(cls) -> dict:
        """Get LLM configuration dictionary."""
        return {
            "base_url": cls.BASE_URL,
            "api_key": cls.API_KEY,
            "model": cls.MODEL_NAME,
            "temperature": cls.TEMPERATURE,
            "max_tokens": cls.MAX_TOKENS,
        }


llm = ChatOpenAI(**Config.get_llm_config())

qdrant_client = QdrantClient(url=Config.QDRANT_URL)

embeddings_model = HuggingFaceEmbeddings(
    model_name="intfloat/e5-small",
    encode_kwargs={'normalize_embeddings': True}
)
col_name = Config.COLLECTION_NAME