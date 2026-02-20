import os
from dotenv import load_dotenv
from starlette.config import Config

load_dotenv()

class Settings:
    """Global application settings"""
    DATABASE_URL = os.getenv("DATABASE_URL")
    SECRET_KEY = os.getenv("SECRET_KEY")
    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 30
    MODEL_FILE_ID = os.getenv("MODEL_FILE_ID")
    SMTP_HOST = os.getenv("SMTP_HOST")
    SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
    SMTP_USER = os.getenv("SMTP_USER")
    SMTP_PASS = os.getenv("SMTP_PASS")
    GITHUB_CLIENT_ID = os.getenv("GITHUB_CLIENT_ID")
    GITHUB_CLIENT_SECRET = os.getenv("GITHUB_CLIENT_SECRET")
    CORS_ORIGINS = ["http://localhost", "http://127.0.0.1", "http://127.0.0.1:8000"]
    
    # Model settings
    MODEL_PATH = "ml_artifacts/DEV-solar_panel_model-v2.h5"
    MODEL_INPUT_SIZE = 224
    
    # AI Model classes
    CLASS_NAMES = ["Bird-drop", "Clean", "Dusty", "Electrical-Damage", "Physical-Damage", "Snow-Covered", "Dirty"]

settings = Settings()

# OAuth config for Starlette
config = Config('.env')
