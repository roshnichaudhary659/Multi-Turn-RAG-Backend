from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "RAG Backend"

    POSTGRES_HOST: str
    POSTGRES_PORT: int
    POSTGRES_DB: str
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str

    REDIS_HOST: str
    REDIS_PORT: int

    QDRANT_HOST: str
    QDRANT_PORT: int
    QDRANT_COLLECTION: str

    OLLAMA_HOST: str
    LLM_MODEL: str
    EMBED_MODEL: str
    LLM_TIMEOUT: int = 300

    class Config:
        env_file = ".env"


settings = Settings()