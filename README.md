# IREG — Plateforme Web Institutionnelle

Institut de Recherche en Environnement de Guinée — plateforme officielle.

**Décret** : D/2024/0134/PRG/CNRD/SGG du 05 juillet 2024
**Tutelle** : Ministère de l'Enseignement Supérieur, de la Recherche Scientifique et de l'Innovation

---

## 🏗️ Stack technique

| Couche | Technologie |
|--------|-------------|
| Backend | Django 5.0 + Django REST Framework |
| Frontend | HTML5, CSS3, JavaScript, Bootstrap 5.3, Bootstrap Icons |
| Base de données | PostgreSQL 15+ (SQLite en dev) |
| Auth | JWT (SimpleJWT) + 2FA TOTP (django-otp) |
| API | REST versionnée `/api/v1/` + Swagger (drf-spectacular) |
| I18n | FR / EN via `django.middleware.locale` + `django-modeltranslation` |
| Cartographie | Leaflet.js (Phase 4) |
| Éditeur riche | TipTap (Phase 5) |

---

## 📁 Structure du projet

```
Site_Ireg/
├── config/                 # Projet Django (settings, urls, wsgi, asgi)
│   └── settings/           # base.py / dev.py / prod.py
├── apps/                   # Apps métier
│   ├── core/               # Accueil, context processor, API router
│   ├── accounts/           # Utilisateurs + RBAC 6 rôles + 2FA
│   ├── institution/        # À propos, gouvernance, décrets
│   ├── departments/        # 5 départements + 10 laboratoires
│   ├── publications/       # Publications scientifiques
│   ├── projects/           # Projets de recherche + Leaflet
│   ├── news/               # Actualités + workflow éditorial
│   ├── events/             # Agenda scientifique
│   ├── library/            # Bibliothèque numérique
│   ├── partners/           # Partenaires
│   ├── contact/            # Formulaire de contact
│   ├── media_library/      # Médiathèque
│   └── audit/              # Journal d'audit
├── templates/              # Templates Django
├── static/                 # CSS, JS, images (dev)
├── media/                  # Uploads utilisateur
├── locale/                 # Traductions FR/EN
└── logs/                   # Journaux applicatifs (rotation quotidienne)
```

---

## 🚀 Installation (développement)

### Prérequis
- Python 3.11+
- pip, virtualenv
- (Optionnel) PostgreSQL 15+ — sinon SQLite est utilisé automatiquement

### Étapes

```powershell
# 1. Cloner le projet et se placer dedans
cd c:\wamp64\www\Site_Ireg

# 2. Créer et activer un environnement virtuel
python -m venv venv
.\venv\Scripts\Activate.ps1

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Créer le fichier .env
Copy-Item .env.example .env
# Puis éditer .env et générer une clé secrète

# 5. Appliquer les migrations
python manage.py migrate

# 6. Créer un super utilisateur
python manage.py createsuperuser

# 7. Lancer le serveur de développement
python manage.py runserver
```

Accès :
- Front-office : http://localhost:8000/fr/
- Admin Django : http://localhost:8000/admin/
- Back-office IREG : http://localhost:8000/fr/manage/
- API REST : http://localhost:8000/api/v1/
- Doc Swagger : http://localhost:8000/api/v1/docs/

---

## 🎨 Charte graphique

| Couleur | Code HEX | Usage |
|---------|----------|-------|
| Vert foncé | `#0E7F3F` | Primaire, boutons, liens |
| Vert clair | `#7EBE44` | Secondaire, accents, feuille du logo |
| Noir/gris | `#231F20` | Texte fort, contours |
| Blanc | `#FFFFFF` | Fond, espaces |

---

## 🔐 Sécurité

- **RBAC** : 6 rôles (Super Admin, Administration, Communication, Chercheur, Éditeur, Visiteur interne)
- **2FA TOTP** obligatoire pour Admin+ (§RGAUTH04)
- **JWT** access 15 min + refresh 7 jours (§RGAUTH01/02)
- **Blocage brute-force** : 5 tentatives → cooldown 30 min (django-axes)
- **Rate limiting** : 100 req/min IP anonyme
- **HTTPS/HSTS** activé en production (`config/settings/prod.py`)
- **CSP / X-Frame-Options / referrer-policy** configurés

---

## 🗺️ Roadmap

- [x] **Phase 1** — Squelette Django + charte + accueil
- [x] **Phase 2** — Modèles de données (13 apps)
- [x] **Phase 3** — Front-office MF01 + MF02 complets
- [x] **Phase 4** — Front-office MF03–MF10 (Leaflet, filtres, hCaptcha - partiel)
- [x] **Phase 5** — Back-office personnalisé (Dashboard - TipTap, workflow restent)
- [x] **Phase 6** — API REST /api/v1/* documentée Swagger
- [ ] **Phase 7** — 2FA, audit logs, sécurité renforcée
- [ ] **Phase 8** — I18n FR/EN, SEO, recherche full-text
- [x] **Phase 9** — Fixtures (5 départements, 10 labos, direction)

---

## � Déploiement (PythonAnywhere)

### Prérequis
- Compte PythonAnywhere (https://www.pythonanywhere.com/)
- Compte GitHub avec le code du projet
- Base de données PostgreSQL (recommandée pour la production)

### Étapes de déploiement

#### 1. Préparer le dépôt GitHub
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/VOTRE_USERNAME/Site_Ireg.git
git push -u origin main
```

#### 2. Configuration PythonAnywhere

**a. Créer un compte et un web app**
- Allez sur PythonAnywhere et créez un compte
- Dans "Web", cliquez sur "Add a new web app"
- Choisissez "Manual configuration" (pas Django)
- Sélectionnez Python 3.11

**b. Cloner le dépôt**
```bash
# Dans la console PythonAnywhere (Bash)
git clone https://github.com/VOTRE_USERNAME/Site_Ireg.git ~/ireg-site
cd ~/ireg-site
```

**c. Créer l'environnement virtuel**
```bash
mkvirtualenv --python=/usr/bin/python3.11 ireg-venv
workon ireg-venv
pip install -r requirements.txt
```

**d. Configurer la base de données**
- Créez une base PostgreSQL sur PythonAnywhere
- Copiez `.env.example` en `.env` et configurez :
```bash
cp .env.example .env
nano .env
```
Variables importantes à configurer :
```
DJANGO_SECRET_KEY=<générez une clé sécurisée>
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=votre-domaine.pythonanywhere.com
DJANGO_SETTINGS_MODULE=config.settings.prod
DATABASE_URL=postgres://user:password@host:port/dbname
EMAIL_HOST=smtp.gmail.com
EMAIL_HOST_USER=votre-email@gmail.com
EMAIL_HOST_PASSWORD=votre-mot-de-passe-app
```

**e. Appliquer les migrations**
```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py collectstatic --noinput
```

**f. Configurer le WSGI**
Dans l'interface PythonAnywhere (Web tab → Code):
```python
import os
import sys

path = '/home/VOTRE_USERNAME/ireg-site'
if path not in sys.path:
    sys.path.append(path)

os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings.prod'

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

**g. Configurer les fichiers statiques**
- Static files path: `/home/VOTRE_USERNAME/ireg-site/staticfiles`
- URL prefix: `/static/`

**h. Déploiement automatique**
Ajoutez ce script dans l'onglet "Web → Reload" :
```bash
cd ~/ireg-site && git pull && workon ireg-venv && pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate --noinput
```

#### 3. Configuration SSL (recommandé)
- Dans l'onglet "Web", activez "Force HTTPS"
- Configurez un certificat SSL gratuit via Let's Encrypt

#### 4. Déploiement futur
Pour mettre à jour le site :
```bash
cd ~/ireg-site
git pull origin main
workon ireg-venv
pip install -r requirements.txt
python manage.py migrate --noinput
python manage.py collectstatic --noinput
```

Ou utilisez le script fourni :
```bash
bash deploy_pythonanywhere.sh
```

---

## �📜 Licence

Confidentiel — Usage institutionnel IREG.
