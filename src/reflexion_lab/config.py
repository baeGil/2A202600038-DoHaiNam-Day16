import os
from pydantic import BaseModel, ConfigDict
from dotenv import load_dotenv

load_dotenv()

class AppConfig(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    # Toggle between Mock, Ollama, and OpenAI
    # Mode can be "mock", "ollama", or "openai"
    RUNTIME_MODE: str = os.getenv("RUNTIME_MODE", "openai")
    
    # Model Configuration
    MODEL_NAME: str = os.getenv("MODEL_NAME", "gpt-4o-mini")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    
    # Reflexion Settings
    MAX_ATTEMPTS: int = 3

config = AppConfig()
