"""WSGI - IREG."""
import os

from django.core.wsgi import get_wsgi_application

# Utilise les settings de production par défaut pour PythonAnywhere
# Override avec DJANGO_SETTINGS_MODULE si nécessaire
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.prod")

application = get_wsgi_application()
