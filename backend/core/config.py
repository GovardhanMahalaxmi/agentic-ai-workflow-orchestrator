from pydantic_settings import BaseSettings
from typing import Literal


class Settings(BaseSettings):
    APP_ENV: Literal["development", "staging", "production"] = "development"
    LOG_LEVEL: str = "INFO"

    # LLM
    LLM_PROVIDER: Literal["oci", "openai", "anthropic"] = "oci"
    OCI_COMPARTMENT_ID: str = ""
    OCI_GENAI_ENDPOINT: str = "https://inference.generativeai.us-chicago-1.oci.oraclecloud.com"
    OCI_MODEL_ID: str = "cohere.command-r-plus"
    ANTHROPIC_API_KEY: str = ""
    OPENAI_API_KEY: str = ""

    # Tools
    TAVILY_API_KEY: str = ""
    ENABLE_CODE_EXECUTION: bool = True

    # Oracle DB
    ORACLE_DB_DSN: str = "localhost:1521/FREEPDB1"
    ORACLE_DB_USER: str = "agent_user"
    ORACLE_DB_PASSWORD: str = ""

    # Redis
    REDIS_URL: str = "redis://localhost:6379"

    # Human-in-the-loop
    HITL_ENABLED: bool = True
    HITL_CONFIDENCE_THRESHOLD: float = 0.7

    # Agent settings
    MAX_ITERATIONS: int = 10
    MAX_TOKENS: int = 2048

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
