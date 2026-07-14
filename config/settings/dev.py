"""Reglages Django - environnement de developpement."""
from .base import *  # noqa: F401,F403
from .base import INSTALLED_APPS, MIDDLEWARE

DEBUG = True
ALLOWED_HOSTS = ["*"]

# Debug toolbar
INSTALLED_APPS += ["debug_toolbar"]
MIDDLEWARE = ["debug_toolbar.middleware.DebugToolbarMiddleware"] + MIDDLEWARE
INTERNAL_IPS = ["127.0.0.1", "localhost"]

# Email : console en dev pour voir les messages dans la sortie du serveur
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Desactive axes en dev pour ne pas se bloquer soi-meme
AXES_ENABLED = False
