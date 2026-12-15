from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    APP_NAME: str = "CodeClaim API"
    ENVIRONMENT: str = "development"
    FRONTEND_URL: str = "http://localhost:5173"
    DATABASE_URL: str
    SUPABASE_JWT_SECRET: str
    SUPABASE_URL:str
    GEMINI_API_KEY: str
    
    model_config=SettingsConfigDict(
        env_file="server/.env",
        env_file_encoding="utf-8",
        extra="ignore",
    )
settings=Settings()