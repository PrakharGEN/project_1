"""
Configuration module for Azure OpenAI settings
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Application configuration"""
    
    # Azure OpenAI Configuration
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', 'ba74191e02fd48939c997781e3a9a766')
    OPENAI_API_VERSION = os.getenv('OPENAI_API_VERSION', '2023-12-01-preview')
    OPENAI_API_BASE = os.getenv('OPENAI_API_BASE', 'https://openai-3ie637jzagqru.openai.azure.com/')
    OPENAI_DEPLOYMENT_NAME = os.getenv('OPENAI_DEPLOYMENT_NAME', 'gpt-4.1')
    
    # LLM Settings
    MAX_TOKENS = int(os.getenv('MAX_TOKENS', '1000'))
    TEMPERATURE = float(os.getenv('TEMPERATURE', '0.7'))
    
    # File Upload Settings
    UPLOAD_FOLDER = 'uploads'
    OUTPUT_FOLDER = 'outputs'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    
    # Allowed file extensions
    ALLOWED_EXTENSIONS = {'xlsx', 'xls', 'docx', 'doc'}


