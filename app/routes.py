from flask import render_template, request, jsonify, redirect, url_for, current_app
from app import db
from app.models import Employee, LeaveRequest, ChatInteraction
from app.nlp_engine import ChatbotNLP
from datetime import datetime, timedelta
import re

nlp_engine = ChatbotNLP()

# Fonction utilitaire pour parser les dates approximatives
def parse_approximate_date(text):
    """Tente de parser une date approximative comme '15 juin' ou 'demain'"""
    today = datetime.now().date()
    # Recherche d'une date au format JJ/MM ou JJ/MM/AAAA
    date_match = re.search(r'(\d{1,2})[/-](\d{1,2})(?:[/-](\d{2,4}))?', text)
    if date_match:
        jour = int(date_match.group(1))
        mois = int(date_match.group(2))
        annee = int(date_match.group(3)) if date_match.group(3) else today.year
        if annee < 100:
            annee += 2000
        try:
            return datetime(annee, mois, jour).date()
        except ValueError:
            pass
    
    # Recherche de "demain"
    if 'demain' in text.lower():
        return today + timedelta(days=1)
    # Recherche de "dans X jours"
    jours_match = re.search(r'dans\s+(\d+)\s+jours?', text.lower())
    if jours_match:
        jours = int(jours_match.group(1))
        return today + timedelta(days=jours)
    
    return None

def detecter_employe(email):
    """Retourne l'employé si l'email correspond, sinon None"""
    if email:
        return Employee.query.filter_by(email=email).first()
    return None

@current_app.route('/')
def index():
    return render_template('index.html')
# Dans app/routes.py - Partie chat() à corriger

@current_app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    user_message = data.get('message', '').strip()
    user_email = data.get('email', '').strip()

    if not user_message:
        return jsonify({'response': "Veuillez saisir un message."})

    employee = detecter_employe(user_email)
    intent = nlp_engine.detect_intent(user_message)
    entities = nlp_engine.extract_entities(user_message)
    bot_response = nlp_engine.generate_response(intent, entities, employee)

    # Gestion spéciale : création de demande de congé
    if intent == 'confirmation':
        # Chercher la dernière demande en attente de l'employé
        if employee:
            # Vérifier s'il y a une demande en attente
            last_pending = LeaveRequest.query.filter_by(
                employee_id=employee.id, 
                statut='en_attente'
            ).order_by(LeaveRequest.date_creation.desc()).first()
            
            if last_pending:
                # Si une demande existe déjà, on ne fait rien
                bot_response = "✅ Votre demande a déjà été enregistrée ! Un RH va la traiter."
            else:
                # Créer une nouvelle demande
                # Utiliser la date extraite ou la date d'aujourd'hui + 7 jours
                date_debut = entities.get('date_debut')
                if not date_debut:
                    date_debut = datetime.now().date() + timedelta(days=7)
                
                date_fin = date_debut + timedelta(days=5)
                new_leave = LeaveRequest(
                    employee_id=employee.id,
                    date_debut=date_debut,
                    date_fin=date_fin,
                    motif=entities.get('motif', 'Demande via chatbot'),
                    statut='en_attente'
                )
                db.session.add(new_leave)
                db.session.commit()
                bot_response = "✅ Votre demande de congé a été enregistrée avec succès ! Un RH va la traiter."
        else:
            bot_response = "⚠️ Veuillez vous identifier (email) pour valider la demande."

    # Sauvegarder l'interaction
    interaction = ChatInteraction(
        employee_id=employee.id if employee else None,
        question=user_message,
        reponse=bot_response,
        intention_detectee=intent
    )
    db.session.add(interaction)
    db.session.commit()

    return jsonify({
        'response': bot_response,
        'intent': intent,
        'entities': entities
    })

@current_app.route('/dashboard')
def dashboard():
    total_demandes = LeaveRequest.query.count()
    demandes_attente = LeaveRequest.query.filter_by(statut='en_attente').count()
    demandes_approuvees = LeaveRequest.query.filter_by(statut='approuve').count()
    
    pending_requests = LeaveRequest.query.filter_by(statut='en_attente').all()
    last_interactions = ChatInteraction.query.order_by(
        ChatInteraction.date_heure.desc()
    ).limit(10).all()
    
    return render_template(
        'dashboard.html',
        total_demandes=total_demandes,
        demandes_attente=demandes_attente,
        demandes_approuvees=demandes_approuvees,
        pending_requests=pending_requests,
        last_interactions=last_interactions
    )

@current_app.route('/approve/<int:request_id>')
def approve_request(request_id):
    leave_req = LeaveRequest.query.get_or_404(request_id)
    leave_req.statut = 'approuve'
    db.session.commit()
    
    emp = Employee.query.get(leave_req.employee_id)
    if emp:
        jours_prendre = (leave_req.date_fin - leave_req.date_debut).days + 1
        emp.solde_conges -= jours_prendre
        db.session.commit()
    return redirect(url_for('dashboard'))