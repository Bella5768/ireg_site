#!/bin/bash
# Script de déploiement pour PythonAnywhere
# À exécuter dans le répertoire du projet sur PythonAnywhere

echo "🚀 Déploiement IREG sur PythonAnywhere..."

# 1. Activer l'environnement virtuel
source ~/ireg-venv/bin/activate

# 2. Aller dans le répertoire du projet
cd ~/ireg-site

# 3. Mettre à jour le code depuis GitHub
git pull origin main

# 4. Installer les dépendances
pip install -r requirements.txt

# 5. Collecter les fichiers statiques
python manage.py collectstatic --noinput

# 6. Appliquer les migrations
python manage.py migrate --noinput

# 7. Redémarrer le serveur web
touch /var/www/ireg_pythonanywhere_com_wsgi.py

echo "✅ Déploiement terminé !"
