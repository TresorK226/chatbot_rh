import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'une_cle_tres_secrete_pour_rh'
    
    # Pour SQLite (alternative plus simple sans PostgreSQL)
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///hr_chatbot.db'  # Utilise SQLite si pas de PostgreSQL
    
    SQLALCHEMY_TRACK_MODIFICATIONS = False