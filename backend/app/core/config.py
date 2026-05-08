from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "LineageIQ"
    DEBUG: bool = True
    DATABASE_URL: str = "sqlite:///./lineageiq.db"
    
    # AI Settings
    ANTHROPIC_API_KEY: str = ""
    
    # Neo4j Settings
    NEO4J_URI: str = "bolt://localhost:7687"
    NEO4J_USER: str = "neo4j"
    NEO4J_PASSWORD: str = "password"
    
    # Redis Settings
    REDIS_URL: str = "redis://localhost:6379/0"
    
    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()
