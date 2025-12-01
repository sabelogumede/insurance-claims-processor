"""Configuration management for the insurance claims processor."""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Application configuration."""
    
    # AWS Configuration
    AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')
    AWS_ACCESS_KEY_ID = os.getenv('AWS_ACCESS_KEY_ID')
    AWS_SECRET_ACCESS_KEY = os.getenv('AWS_SECRET_ACCESS_KEY')
    
    # S3 Configuration
    S3_BUCKET_NAME = os.getenv('S3_BUCKET_NAME', 'claim-documents-poc-xyz')
    S3_CLAIMS_PREFIX = 'claims/'
    
    # Bedrock Configuration
    BEDROCK_MODEL_ID = os.getenv('BEDROCK_MODEL_ID', 'anthropic.claude-v2')
    BEDROCK_ALTERNATE_MODEL = os.getenv('BEDROCK_ALTERNATE_MODEL', 'anthropic.claude-instant-v1')
    
    # Available models for comparison
    AVAILABLE_MODELS = [
        'anthropic.claude-v2',
        'anthropic.claude-instant-v1',
        'anthropic.claude-3-sonnet-20240229-v1:0',
    ]
    
    # Application Settings
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    @classmethod
    def validate(cls):
        """Validate required configuration."""
        if not cls.S3_BUCKET_NAME:
            raise ValueError("S3_BUCKET_NAME is required")
        
        return True
