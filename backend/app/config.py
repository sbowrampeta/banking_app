from pydantic_settings import BaseSettings
from functools import lru_cache
import os

class Settings(BaseSettings):
    # Database
    database_url: str = "sqlite:///./banking.db"
    
    # Security
    secret_key: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Interest rates (annual percentage)
    savings_interest_rate: float = 3.5
    checking_interest_rate: float = 0.5
    
    # App
    app_name: str = "Retail Banking API"
    debug: bool = False
    
    model_config = {"env_file": ".env"}

@lru_cache()
def get_settings():
    return Settings()
