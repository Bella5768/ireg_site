"""Reglages Django - environnement de production."""
from .base import *  # noqa: F401,F403

DEBUG = False

# --- WhiteNoise pour fichiers statiques ---
MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")
STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"

# --- HTTPS obligatoire ---
# Commentez temporairement pour le premier déploiement sans SSL
# SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# --- Anti-CSRF renforce (§8.2) ---
CSRF_COOKIE_SAMESITE = "Strict"
SESSION_COOKIE_SAMESITE = "Lax"

# --- HSTS (Helmet-equivalent) ---
# Commentez temporairement pour le premier déploiement sans SSL
# SECURE_HSTS_SECONDS = 60 * 60 * 24 * 365
# SECURE_HSTS_INCLUDE_SUBDOMAINS = True
# SECURE_HSTS_PRELOAD = True

# --- Anti-XSS / clickjacking / MIME sniffing ---
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
X_FRAME_OPTIONS = "DENY"
