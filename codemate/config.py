import os
import json
from dotenv import load_dotenv

load_dotenv()

# Try to load from JSON file first, then fall back to .env
def load_google_credentials():
    try:
        # First try to load from JSON file
        if os.path.exists('client_secret.json'):
            with open('client_secret.json', 'r') as f:
                config_data = json.load(f)
                client_id = config_data['web']['client_id']
                client_secret = config_data['web']['client_secret']
                return client_id, client_secret
    except Exception as e:
        print(f"Error loading from JSON: {e}")
    
    # Fall back to .env file
    client_id = os.getenv('GOOGLE_CLIENT_ID')
    client_secret = os.getenv('GOOGLE_CLIENT_SECRET')
    return client_id, client_secret

# Load credentials
GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET = load_google_credentials()

# Redirect URI - MUST match exactly what's in Google Cloud Console
GOOGLE_REDIRECT_URI = "http://localhost:8501/"

# OpenAI Configuration
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

# App Configuration
SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-here')

def validate_config():
    errors = []
    if not GOOGLE_CLIENT_ID:
        errors.append("GOOGLE_CLIENT_ID is missing. Check client_secret.json or .env file")
    if not GOOGLE_CLIENT_SECRET:
        errors.append("GOOGLE_CLIENT_SECRET is missing. Check client_secret.json or .env file")
    if not OPENAI_API_KEY:
        errors.append("OPENAI_API_KEY is missing from .env file")
    return errors