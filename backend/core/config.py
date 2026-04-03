# backend/core/config.py
import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """
    All environment variables are read from a .env file only.
    No defaults are provided — everything must be in .env file.
    """

    # JWT
    SECRET_KEY: str = os.getenv("SECRET_KEY","")
    ALGORITHM: str = os.getenv("ALGORITHM","")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES",30))

    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL","")

    # ChromaDB
    CHROMA_PERSIST_DIR: str = os.getenv("CHROMA_PERSIST_DIR","")

    # LLM Config
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER","")
    MODEL_TEMPERATURE: float = float(os.getenv("MODEL_TEMPERATURE",0.0))

    # Ollama
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL","")

    # GROQ
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY","")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Single instance imported everywhere — never instantiate Settings() twice
settings = Settings()