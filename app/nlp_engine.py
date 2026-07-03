import re
from datetime import datetime, timedelta
import calendar

class ChatbotNLP:
    def __init__(self):
        self.intent_keywords = {
            'demande_conge': [
                'congé', 'vacances', 'absence', 'rtt', 'poser un congé', 
                'prendre des vacances', 'partir', 'arrêt', 'congés', 'vac'
            ],
            'info_paie': [
                'salaire', 'paie', 'fiche de paie', 'brut', 'net', 
                'prime', 'rémunération', 'soldes', 'paye'
            ],
            'politique_rh': [
                'règlement', 'politique', 'interne', 'procédure', 
                'rh', 'ressources humaines', 'statut', 'disposition', 'règle'
            ],
            'remboursement': [
                'remboursement', 'frais', 'note de frais', 
                'justificatif', 'argent', 'dépense', 'rembourser'
            ]
        }
        
        # Mois en français
        self.mois_fr = {
            'janvier': 1, 'février': 2, 'mars': 3, 'avril': 4,
            'mai': 5, 'juin': 6, 'juillet': 7, 'août': 8,
            'septembre': 9, 'octobre': 10, 'novembre': 11, 'décembre': 12
        }

    def detect_intent(self, text):
        """Détection d'intention basée sur les mots-clés"""
        text_lower = text.lower()
        
        # Détection de phrases de confirmation
        if any(word in text_lower for word in ['oui', 'valide', 'ok', 'd\'accord', 'je valide', 'confirme']):
            return 'confirmation'
        
        for intent, keywords in self.intent_keywords.items():
            for kw in keywords:
                if kw in text_lower:
                    return intent
        return 'generale'

    def extract_entities(self, text):
        """Extraction améliorée des entités - Version CORRIGÉE"""
        entities = {
            'dates': [],
            'montant': None,
            'motif': None,
            'date_debut': None,
            'date_fin': None
        }

        text_lower = text.lower()
        date_trouvee = False
        
        # === PATTERN 1: JJ/MM ou JJ/MM/AAAA ===
        pattern1 = re.search(r'(\d{1,2})[/-](\d{1,2})(?:[/-](\d{2,4}))?', text)
        if pattern1:
            jour = int(pattern1.group(1))
            mois = int(pattern1.group(2))
            annee = int(pattern1.group(3)) if pattern1.group(3) else datetime.now().year
            if annee < 100:
                annee += 2000
            try:
                date_obj = datetime(annee, mois, jour).date()
                entities['dates'].append(date_obj.strftime('%d/%m/%Y'))
                entities['date_debut'] = date_obj
                date_trouvee = True
            except ValueError:
                pass
        
        # === PATTERN 2: "25 juillet" ou "25/07" ===
        if not date_trouvee:
            pattern2 = re.search(r'(\d{1,2})\s+(janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre)', text_lower)
            if pattern2:
                jour = int(pattern2.group(1))
                mois_str = pattern2.group(2)
                mois = self.mois_fr.get(mois_str, 1)
                annee = datetime.now().year
                try:
                    date_obj = datetime(annee, mois, jour).date()
                    entities['dates'].append(date_obj.strftime('%d/%m/%Y'))
                    entities['date_debut'] = date_obj
                    date_trouvee = True
                except ValueError:
                    pass
        
        # === PATTERN 3: "demain" ===
        if not date_trouvee and 'demain' in text_lower:
            date_obj = datetime.now().date() + timedelta(days=1)
            entities['dates'].append(date_obj.strftime('%d/%m/%Y'))
            entities['date_debut'] = date_obj
            date_trouvee = True
        
        # === PATTERN 4: "aujourd'hui" ===
        if not date_trouvee and 'aujourd\'hui' in text_lower or 'aujourdhui' in text_lower:
            date_obj = datetime.now().date()
            entities['dates'].append(date_obj.strftime('%d/%m/%Y'))
            entities['date_debut'] = date_obj
            date_trouvee = True
        
        # === PATTERN 5: "dans X jours" ===
        if not date_trouvee:
            pattern5 = re.search(r'dans\s+(\d+)\s+jours?', text_lower)
            if pattern5:
                jours = int(pattern5.group(1))
                date_obj = datetime.now().date() + timedelta(days=jours)
                entities['dates'].append(date_obj.strftime('%d/%m/%Y'))
                entities['date_debut'] = date_obj
                date_trouvee = True
        
        # === PATTERN 6: Extraction générique - on cherche n'importe quel nombre ===
        if not date_trouvee:
            # Chercher "le XX" ou "XX mois"
            pattern6 = re.search(r'(?:le\s+)?(\d{1,2})(?:\s+(?:janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre))?', text_lower)
            if pattern6:
                jour = int(pattern6.group(1))
                # Si un mois est mentionné plus tard dans le texte
                mois_match = re.search(r'(janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre)', text_lower)
                if mois_match:
                    mois = self.mois_fr.get(mois_match.group(1), 1)
                    annee = datetime.now().year
                    try:
                        date_obj = datetime(annee, mois, jour).date()
                        entities['dates'].append(date_obj.strftime('%d/%m/%Y'))
                        entities['date_debut'] = date_obj
                        date_trouvee = True
                    except ValueError:
                        pass
        
        # Si aucune date trouvée, essayer de trouver juste "le XX"
        if not date_trouvee:
            pattern7 = re.search(r'le\s+(\d{1,2})', text_lower)
            if pattern7:
                jour = int(pattern7.group(1))
                mois = datetime.now().month
                annee = datetime.now().year
                try:
                    date_obj = datetime(annee, mois, jour).date()
                    entities['dates'].append(date_obj.strftime('%d/%m/%Y'))
                    entities['date_debut'] = date_obj
                    date_trouvee = True
                except ValueError:
                    pass
        
        # === Extraction des montants ===
        montant_match = re.search(r'(\d+)\s*(?:euros?|€|e)', text, re.IGNORECASE)
        if montant_match:
            entities['montant'] = float(montant_match.group(1))
        
        # === Extraction du motif ===
        if 'pour' in text_lower or 'motif' in text_lower:
            parts = re.split(r'(pour|motif|car)', text, flags=re.IGNORECASE)
            if len(parts) > 2:
                entities['motif'] = parts[2].strip()
        
        return entities

    def generate_response(self, intent, entities, employee=None):
        """Génération de réponse"""
        
        if intent == 'confirmation':
            return "✅ Demande confirmée et enregistrée ! Un RH va la traiter."
        
        if intent == 'demande_conge':
            # Vérifier si une date a été trouvée
            if entities.get('date_debut'):
                date_str = entities['date_debut'].strftime('%d/%m/%Y')
                solde = f"{employee.solde_conges} jours" if employee else 'N/A'
                return (f"📅 J'ai noté votre demande de congé à partir du {date_str}. "
                        f"Votre solde actuel est de {solde}. "
                        f"Voulez-vous confirmer cette demande ? (Répondez 'Oui')")
            elif entities.get('dates') and len(entities['dates']) > 0:
                date_str = entities['dates'][0]
                solde = f"{employee.solde_conges} jours" if employee else 'N/A'
                return (f"📅 J'ai noté votre demande de congé à partir du {date_str}. "
                        f"Votre solde actuel est de {solde}. "
                        f"Voulez-vous confirmer cette demande ? (Répondez 'Oui')")
            else:
                return "📅 Pour une demande de congé, précisez la date (ex: 15/06 ou demain)."

        elif intent == 'info_paie':
            if employee:
                montant_net = 2000 + (employee.id * 50)
                return (f"💰 Salaire net : {montant_net} €. "
                        f"Prochaine paie : le 28 du mois.")
            else:
                return "💰 Veuillez vous identifier (email) pour consulter votre paie."

        elif intent == 'politique_rh':
            return ("📋 **Politique RH** : 25 jours de congés annuels. "
                    "Demandes à soumettre 2 semaines à l'avance.")

        elif intent == 'remboursement':
            if entities.get('montant'):
                return (f"💶 Remboursement de {entities['montant']} € enregistré. "
                        f"Merci de fournir le justificatif.")
            else:
                return "💶 Indiquez le montant à rembourser (ex: 150 euros)."

        else:
            return ("🤖 Assistant RH - Je peux vous aider pour : "
                    "les congés, la paie, les politiques RH, les remboursements.")