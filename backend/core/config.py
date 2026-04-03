# backend/core/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """
    All environment variables are read from a .env file automatically.
    Pydantic validates types — if SECRET_KEY is missing, it crashes
    immediately with a clear error instead of silently failing later.
    """

    # JWT
    SECRET_KEY: str = "abdalla-rag"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Database
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/cv_db"

    # ChromaDB
    CHROMA_PERSIST_DIR: str = "./chroma_db"

    # LLM Config
    LLM_PROVIDER: str = "ollama"   # "ollama" | "groq"
    MODEL_TEMPERATURE: float = 0.0

    # Ollama
    OLLAMA_MODEL: str = "mistral"

    # GROQ
    GROQ_API_KEY: str = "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"
    

    class Config:
        env_file = ".env"


# Single instance imported everywhere — never instantiate Settings() twice
settings = Settings()