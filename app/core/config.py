import os
from typing import List
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""
    
    # Server Configuration
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # API Keys
    GEMINI_API_KEY: str = ""
    
    # Database Configuration (MongoDB)
    MONGODB_URL: str = "mongodb://localhost:27017/jharkhand_guide"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALLOWED_ORIGINS: str = "*"  # Simple string for now
    
    # Language Support
    SUPPORTED_LANGUAGES: str = "hi,en,kha,sat,ho,kur,mun,hin"  # String for now
    DEFAULT_LANGUAGE: str = "hi"
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "./logs/jharkhand-guide.log"
    
    @property
    def allowed_origins_list(self) -> List[str]:
        """Convert ALLOWED_ORIGINS string to list"""
        if self.ALLOWED_ORIGINS == "*":
            return ["*"]
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]
    
    @property 
    def supported_languages_list(self) -> List[str]:
        """Convert SUPPORTED_LANGUAGES string to list"""
        return [lang.strip() for lang in self.SUPPORTED_LANGUAGES.split(",")]
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"  # Ignore extra fields


settings = Settings()
