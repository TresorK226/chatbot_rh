from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from config import Config

# Initialisation de la base de données EN DEHORS de la fonction
db = SQLAlchemy()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialisation de la BDD avec l'app
    db.init_app(app)
    
    # Import des routes APRÈS l'initialisation pour éviter les imports circulaires
    with app.app_context():
        from app import routes
        from app import models
        db.create_all()  # Crée les tables si elles n'existent pas
        
    return app