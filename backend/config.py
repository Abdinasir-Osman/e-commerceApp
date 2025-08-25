from pydantic_settings import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    # Database
    database_url: str = "mysql+mysqlconnector://FP_161:0t)(SKCCZVVQmtm1@localhost:3306/e-comerce"
    
    # JWT
    secret_key: str = "your-secret-key-change-this-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 10080  # 7 days
    
    # File Upload
    upload_dir: str = "uploads"
    max_file_size: int = 10485760  # 10MB
    
    # SMS/WhatsApp (Phase 2)
    sms_api_key: Optional[str] = None
    sms_api_secret: Optional[str] = None
    
    # Payment (Phase 2)
    mobile_money_api_key: Optional[str] = None
    
    # Server
    debug: bool = True
    host: str = "0.0.0.0"
    port: int = 8000
    
    class Config:
        env_file = ".env"

settings = Settings()

# Create upload directory if it doesn't exist
os.makedirs(settings.upload_dir, exist_ok=True)
