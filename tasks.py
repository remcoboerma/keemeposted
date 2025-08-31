from fabric import task
from edwh import check_env
import os

@task
def setup(c):
    """Setup the project environment"""
    print("Setting up News Aggregator environment...")
    
    # Define environment variables with defaults
    env_vars = {
        'POSTGRES_DB': 'postgres',
        'POSTGRES_USER': 'postgres', 
        'POSTGRES_PASSWORD': 'your_secure_password_here',
        'POSTGRES_HOST': 'db',
        'POSTGRES_PORT': '5432',
        'SECRET_KEY': 'your_secret_key_for_jwt_here',
        'SMTP_SERVER': 'smtp.gmail.com',
        'SMTP_PORT': '587',
        'SMTP_USERNAME': 'your_email@gmail.com',
        'SMTP_PASSWORD': 'your_app_password',
        'REDIS_URL': 'redis://redis:6379/0',
        'DEFAULT_OPENAI_URL': 'https://openrouter.ai/api/v1',
        'DEFAULT_OPENAI_KEY': 'your_openrouter_key',
        'DEFAULT_OPENAI_MODEL': 'anthropic/claude-3-haiku',
        'APP_DOMAIN': 'localhost:8000',
        'APP_PROTOCOL': 'http'
    }
    
    check_env('.env', env_vars)
    print("Environment setup complete!")
