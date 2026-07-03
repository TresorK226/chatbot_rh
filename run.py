from app import create_app

app = create_app()

if __name__ == '__main__':
    print("🚀 Lancement du Chatbot RH sur http://localhost:5000")
    print("📝 Utilisez l'email d'un employé pour les demandes personnalisées")
    print("   Exemple: sophie.martin@fonction-publique.fr")
    app.run(debug=True, host='0.0.0.0', port=5000)