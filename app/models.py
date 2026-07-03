from app import db
from datetime import datetime

class Employee(db.Model):
    __tablename__ = 'employees'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    prenom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    service = db.Column(db.String(100))
    solde_conges = db.Column(db.Float, default=25.0)

    demandes = db.relationship('LeaveRequest', backref='employe', lazy=True)
    interactions = db.relationship('ChatInteraction', backref='employe', lazy=True)

    def __repr__(self):
        return f"<Employee {self.prenom} {self.nom}>"


class LeaveRequest(db.Model):
    __tablename__ = 'leave_requests'
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=False)
    date_debut = db.Column(db.Date, nullable=False)
    date_fin = db.Column(db.Date, nullable=False)
    motif = db.Column(db.String(255))
    statut = db.Column(db.String(50), default='en_attente')
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<LeaveRequest {self.employee_id} - {self.statut}>"


class ChatInteraction(db.Model):
    __tablename__ = 'chat_interactions'
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=True)
    question = db.Column(db.Text, nullable=False)
    reponse = db.Column(db.Text, nullable=False)
    intention_detectee = db.Column(db.String(50))
    date_heure = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<ChatInteraction {self.id} - {self.intention_detectee}>"