# Chatbot RH - Fonction Publique

## Description
Assistant conversationnel pour la gestion des ressources humaines. Permet aux agents de poser des questions sur les congés, la paie, les politiques RH et de soumettre des demandes via chat.

## Architecture
- **Backend** : Flask (Python)
- **NLP** : SpaCy (modèle français)
- **Base de données** : PostgreSQL (via SQLAlchemy)
- **Frontend** : Bootstrap + Jinja2

## Installation
1. Créer un environnement virtuel : `python -m venv venv`
2. Activer : `source venv/bin/activate` (ou `venv\Scripts\activate` sous Windows)
3. Installer les dépendances : `pip install -r requirements.txt`
4. Télécharger le modèle SpaCy : `python -m spacy download fr_core_news_sm`
5. Configurer PostgreSQL et créer la base `hr_chatbot_db`
6. Modifier `config.py` avec vos identifiants BDD
7. Peupler la base : `python data/seed.py`
8. Lancer l'application : `python run.py`

## Fonctionnalités clés
- Détection d'intentions : congés, paie, politique, remboursement.
- Extraction de dates et montants.
- Soumission de demandes de congés.
- Tableau de bord RH pour validation.
- Historique des conversations.