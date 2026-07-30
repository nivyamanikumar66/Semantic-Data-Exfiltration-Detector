import os
from pathlib import Path
from pydantic_settings import BaseSettings

_backend_dir = Path(__file__).resolve().parents[1]
_default_db = (_backend_dir / "semantic_exfil.db").as_posix()

class Settings(BaseSettings):
    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{_default_db}")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "openai")
    
    # Risk scoring thresholds (Cosine similarity & combined scores)
    DEFAULT_THRESHOLD_LOW: float = 0.40
    DEFAULT_THRESHOLD_MEDIUM: float = 0.55
    DEFAULT_THRESHOLD_HIGH: float = 0.70
    DEFAULT_THRESHOLD_CRITICAL: float = 0.85
    
    # Weights for hybrid risk score (must sum to 1.0)
    DEFAULT_WEIGHT_SEMANTIC: float = 0.50
    DEFAULT_WEIGHT_FACTUAL: float = 0.50
    
    # System enforcement mode default (MONITOR / ENFORCE)
    DEFAULT_ENFORCEMENT_MODE: str = "MONITOR"
    
    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
