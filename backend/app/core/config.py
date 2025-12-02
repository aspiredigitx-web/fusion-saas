from pydantic_settings import BaseSettings
from pathlib import Path
import os

# Resolve .env path relative to backend root (two levels up from this file)
BACKEND_ROOT = Path(__file__).parent.parent.parent
ENV_FILE = BACKEND_ROOT / ".env"

class Settings(BaseSettings):
    SUPABASE_URL: str = ""
    SUPABASE_KEY: str = ""
    JWT_SECRET: str = "mysecret"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24
    
    # LLM API Keys
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
    PERPLEXITY_API_KEY: str = os.getenv("PERPLEXITY_API_KEY", "")
    GROK_API_KEY: str = os.getenv("XAI_API_KEY", "")
    XAI_API_KEY: str = os.getenv("XAI_API_KEY", "")
    
    # Communication API Keys
    RESEND_API_KEY: str = os.getenv("RESEND_API_KEY", "")
    
    # Twilio Configuration
    TWILIO_ACCOUNT_SID: str = os.getenv("TWILIO_ACCOUNT_SID", "")
    TWILIO_AUTH_TOKEN: str = os.getenv("TWILIO_AUTH_TOKEN", "")
    TWILIO_PHONE_NUMBER: str = os.getenv("TWILIO_PHONE_NUMBER", "")
    
    class Config:
        env_file = str(ENV_FILE)
        case_sensitive = True

settings = Settings()
