# config.py - all configuration settings

import os
from dotenv import load_dotenv

# Load .env from the same directory as this config file
ENV_PATH = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(dotenv_path=ENV_PATH)

# Database
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, 'instance', 'leadgen.db')
SQLALCHEMY_DATABASE_URI = f'sqlite:///{DATABASE_PATH}'

# Groq API
GROQ_API_KEY = os.getenv('GROQ_API_KEY') or ''
GROQ_MODEL = os.getenv('GROQ_MODEL') or 'llama3-70b-8192'  # fast & capable

# Scraping
DEFAULT_API_SOURCE = "https://jsonplaceholder.typicode.com/users"

# Email (optional SMTP)
SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
SMTP_USER = os.getenv('SMTP_USER') or ''
SMTP_PASS = os.getenv('SMTP_PASS') or ''

__all__ = ['SQLALCHEMY_DATABASE_URI', 'GROQ_API_KEY', 'GROQ_MODEL', 'DEFAULT_API_SOURCE', 'SMTP_SERVER', 'SMTP_PORT', 'SMTP_USER', 'SMTP_PASS']