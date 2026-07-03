from app import create_app, db
from app.models import Employee, LeaveRequest
from datetime import datetime, timedelta
import random

app = create_app()

def seed_data():
    with app.app_context():
        # Supprimer et recréer les tables
        db.drop_all()
        db.create_all()

        employes = [
            Employee(nom='Martin', prenom='Sophie', email='sophie.martin@fonction-publique.fr', service='Finances', solde_conges=25),
            Employee(nom='Dubois', prenom='Jean', email='jean.dubois@fonction-publique.fr', service='RH', solde_conges=22),
            Employee(nom='Petit', prenom='Claire', email='claire.petit@fonction-publique.fr', service='Informatique', solde_conges=18),
            Employee(nom='Bernard', prenom='Luc', email='luc.bernard@fonction-publique.fr', service='Logistique', solde_conges=30),
        ]
        db.session.add_all(employes)
        db.session.commit()

        statuses = ['approuve', 'refuse', 'en_attente']
        for i in range(10):
            emp = random.choice(employes)
            debut = datetime.now().date() + timedelta(days=random.randint(-30, 30))
            fin = debut + timedelta(days=random.randint(1, 5))
            req = LeaveRequest(
                employee_id=emp.id,
                date_debut=debut,
                date_fin=fin,
                motif=f"Demande {i+1}",
                statut=random.choice(statuses)
            )
            db.session.add(req)
        
        db.session.commit()
        print("✅ Base de données peuplée avec succès !")
        print(f"📊 {Employee.query.count()} employés créés.")
        print(f"📊 {LeaveRequest.query.count()} demandes de congés créées.")

if __name__ == '__main__':
    seed_data()