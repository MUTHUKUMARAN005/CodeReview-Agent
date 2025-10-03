"""
Configuration module for the Code Review Agent
"""

import os
from dotenv import load_dotenv

class Config:
    """Configuration class for the Code Review Agent"""
    
    def __init__(self, env_file='.env'):
        """Initialize configuration from environment variables or .env file"""
        load_dotenv(env_file)
        
        # Gemini AI configuration
        self.gemini_api_key = os.getenv('GEMINI_API_KEY')
        self.gemini_model = os.getenv('GEMINI_MODEL', 'gemini-2.5-pro')
        self.temperature = float(os.getenv('TEMPERATURE', '0.2'))
        self.max_tokens = int(os.getenv('MAX_TOKENS', '8192'))
        
        # GitHub configuration (optional)
        self.github_token = os.getenv('GITHUB_TOKEN', '')
        self.github_username = os.getenv('GITHUB_USERNAME', '')
        
        # Review configuration
        self.max_files_per_review = int(os.getenv('MAX_FILES_PER_REVIEW', '10'))
        self.max_lines_per_file = int(os.getenv('MAX_LINES_PER_FILE', '500'))
        self.review_comment_prefix = os.getenv('REVIEW_COMMENT_PREFIX', '🤖 AI Review: ')
        
    def validate(self):
        """Validate that required configuration is present"""
        if not self.gemini_api_key:
            raise ValueError("GEMINI_API_KEY is required")
        
        return True