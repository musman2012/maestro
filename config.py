import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class for the application."""
    
    # API Keys
    FAL_KEY = os.getenv('FAL_KEY', '27ca0170-24d3-4223-a1bc-7f4861f3a6b9:2504c88f94efb617bdacf30de935ad0f')
    GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY', 'AIzaSyD7uB3zAZaa8UVZB59T9Ah17xMGO89odm8')
    
    # Flask configuration
    # SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-here')
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    
    # API configuration
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size 