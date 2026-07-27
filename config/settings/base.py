"""
IREG - Reglages Django communs (base).

Ce fichier contient la configuration partagee entre les environnements
dev / prod. Les variantes specifiques surchargent ces valeurs.
"""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# ------------------------------------------------------------------
# Chemins
# ------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(BASE_DIR / ".env")


def env(key: str, default: str | None = None) -> str | None:
    return os.environ.get(key, default)


def env_bool(key: str, default: bool = False) -> bool:
    val = os.environ.get(key)
    if val is None:
        return default
    return val.strip().lower() in {"1", "true", "yes", "on"}


def env_list(key: str, default: list[str] | None = None) -> list[str]:
    raw = os.environ.get(key, "")
    if not raw:
        return default or []
    return [item.strip() for item in raw.split(",") if item.strip()]


# ------------------------------------------------------------------
# Securite
# ------------------------------------------------------------------
SECRET_KEY = env("DJANGO_SECRET_KEY", "insecure-dev-key-change-me")
DEBUG = env_bool("DJANGO_DEBUG", True)
ALLOWED_HOSTS = env_list(
    "DJANGO_ALLOWED_HOSTS",
    ["localhost", "127.0.0.1", "ireg.edu.gn", "www.ireg.edu.gn"],
)
CSRF_TRUSTED_ORIGINS = env_list(
    "CSRF_TRUSTED_ORIGINS",
    ["http://localhost", "http://127.0.0.1", "https://ireg.edu.gn", "https://www.ireg.edu.gn"],
)

# ------------------------------------------------------------------
# Applications
# ------------------------------------------------------------------
DJANGO_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sitemaps",
    "django.contrib.humanize",
]

THIRD_PARTY_APPS = [
    "rest_framework",
    "rest_framework_simplejwt",
    "drf_spectacular",
    "django_filters",
    "corsheaders",
    "django_extensions",
    "axes",
    "django_otp",
]

LOCAL_APPS = [
    "apps.core",
    "apps.accounts",
    "apps.institution",
    "apps.departments",
    "apps.publications",
    "apps.projects",
    "apps.news",
    "apps.events",
    "apps.library",
    "apps.partners",
    "apps.contact",
    "apps.media_library",
    "apps.audit",
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

# ------------------------------------------------------------------
# Middlewares
# ------------------------------------------------------------------
MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",   # i18n FR/EN
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "axes.middleware.AxesMiddleware",              # blocage brute-force
    "apps.audit.middleware.AuditMiddleware",       # journal d'audit
]

ROOT_URLCONF = "config.urls"

# ------------------------------------------------------------------
# Templates
# ------------------------------------------------------------------
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.template.context_processors.i18n",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "apps.core.context_processors.site_context",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

# ------------------------------------------------------------------
# Base de donnees
# ------------------------------------------------------------------
DATABASE_URL = env("DATABASE_URL", "")

if DATABASE_URL:
    # Parseur URL simple postgres://user:pwd@host:port/db
    import re
    m = re.match(
        r"^(?P<engine>postgres(?:ql)?|sqlite)://"
        r"(?:(?P<user>[^:]+):(?P<pwd>[^@]*)@)?"
        r"(?P<host>[^:/]+)(?::(?P<port>\d+))?/(?P<name>.+)$",
        DATABASE_URL,
    )
    if not m:
        raise ValueError("DATABASE_URL mal forme")
    parts = m.groupdict()
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": parts["name"],
            "USER": parts["user"] or "",
            "PASSWORD": parts["pwd"] or "",
            "HOST": parts["host"],
            "PORT": parts["port"] or "5432",
        }
    }
else:
    # Fallback SQLite pour developpement rapide
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ------------------------------------------------------------------
# Modele utilisateur personnalise (RBAC 6 roles)
# ------------------------------------------------------------------
AUTH_USER_MODEL = "accounts.User"

AUTHENTICATION_BACKENDS = [
    "axes.backends.AxesStandaloneBackend",   # doit etre en premier
    "django.contrib.auth.backends.ModelBackend",
]

# Back-office login
LOGIN_URL = "/fr/manage/login/"
LOGOUT_REDIRECT_URL = "/fr/manage/login/"

# Messages : tag Bootstrap pour les erreurs
from django.contrib.messages import constants as message_constants  # noqa: E402
MESSAGE_TAGS = {message_constants.ERROR: "danger"}

# RGAUTH03 - mot de passe min 10 caracteres
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": 10},
    },
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# django-axes : blocage compte apres 5 tentatives, cooldown 30 min
AXES_FAILURE_LIMIT = 5
AXES_COOLOFF_TIME = 0.5          # heures
AXES_LOCKOUT_PARAMETERS = ["username", "ip_address"]
AXES_RESET_ON_SUCCESS = True

# RGAUTH06 - deconnexion automatique apres 30 min
SESSION_COOKIE_AGE = 30 * 60
SESSION_SAVE_EVERY_REQUEST = True
SESSION_EXPIRE_AT_BROWSER_CLOSE = False

# ------------------------------------------------------------------
# Internationalisation (FR par defaut + EN)
# ------------------------------------------------------------------
LANGUAGE_CODE = env("LANGUAGE_CODE", "fr")
TIME_ZONE = "Africa/Conakry"
USE_I18N = True
USE_L10N = True
USE_TZ = True

LANGUAGES = [
    ("fr", "Francais"),
    ("en", "English"),
]

LOCALE_PATHS = [BASE_DIR / "locale"]

# ------------------------------------------------------------------
# Fichiers statiques & medias
# ------------------------------------------------------------------
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# Limites upload (5 Mo images / 10 Mo documents controlees dans les forms)
DATA_UPLOAD_MAX_MEMORY_SIZE = 12 * 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = 12 * 1024 * 1024

# ------------------------------------------------------------------
# Email
# ------------------------------------------------------------------
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = env("EMAIL_HOST", "localhost")
EMAIL_PORT = int(env("EMAIL_PORT", "587") or 587)
EMAIL_HOST_USER = env("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = env_bool("EMAIL_USE_TLS", True)
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", "IREG <noreply@ireg.edu.gn>")
CONTACT_RECIPIENT = env("CONTACT_RECIPIENT", "contact@ireg.edu.gn")

# ------------------------------------------------------------------
# hCaptcha (formulaire contact - RGCON01/02/05)
# ------------------------------------------------------------------
HCAPTCHA_SITE_KEY = env("HCAPTCHA_SITE_KEY", "")
HCAPTCHA_SECRET_KEY = env("HCAPTCHA_SECRET_KEY", "")

# ------------------------------------------------------------------
# REST Framework
# ------------------------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticatedOrReadOnly",
    ),
    "DEFAULT_FILTER_BACKENDS": (
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ),
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 10,
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "anon": "100/min",   # rate limit public §8.2
        "user": "300/min",
    },
}

# drf-spectacular (Swagger)
SPECTACULAR_SETTINGS = {
    "TITLE": "IREG API",
    "DESCRIPTION": "API REST pour l'Institut de Recherche en Environnement de Guinee",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
}

# django-otp (2FA TOTP)
OTP_TOTP_ISSUER = "IREG"
OTP_TOTP_THROTTLE_FACTOR = 1

# --- Simple JWT (RGAUTH01/02) ---
from datetime import timedelta
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=15),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "AUTH_HEADER_TYPES": ("Bearer",),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
}

# --- drf-spectacular (Swagger) ---
SPECTACULAR_SETTINGS = {
    "TITLE": "IREG API",
    "DESCRIPTION": "API publique et privee de la plateforme IREG",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "SCHEMA_PATH_PREFIX": r"/api/v1",
}

# ------------------------------------------------------------------
# CORS
# ------------------------------------------------------------------
CORS_ALLOWED_ORIGINS = env_list(
    "CORS_ALLOWED_ORIGINS",
    ["http://localhost", "http://127.0.0.1"],
)
CORS_ALLOW_CREDENTIALS = True

# ------------------------------------------------------------------
# Logging (Winston-equivalent avec rotation quotidienne)
# ------------------------------------------------------------------
LOGS_DIR = BASE_DIR / "logs"
LOGS_DIR.mkdir(exist_ok=True)

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "{asctime} [{levelname}] {name}: {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "verbose"},
        "file": {
            "class": "logging.handlers.TimedRotatingFileHandler",
            "filename": LOGS_DIR / "ireg.log",
            "when": "midnight",
            "backupCount": 30,
            "formatter": "verbose",
            "encoding": "utf-8",
        },
    },
    "root": {"handlers": ["console", "file"], "level": "INFO"},
    "loggers": {
        "django": {"handlers": ["console", "file"], "level": "INFO", "propagate": False},
        "ireg": {"handlers": ["console", "file"], "level": "INFO", "propagate": False},
    },
}

# ------------------------------------------------------------------
# Institutionnel (utilise dans les templates & meta SEO)
# ------------------------------------------------------------------
IREG_SITE = {
    "name": "IREG",
    "long_name": "Institut de Recherche en Environnement de Guinee",
    "tutelle": "Ministere de l'Enseignement Superieur, de la Recherche Scientifique et de l'Innovation",
    "devise": "Travail - Justice - Solidarite",
    "decret": "D/2024/0134/PRG/CNRD/SGG du 05 juillet 2024",
    "email": "contact@ireg.edu.gn",
    "domain": "ireg.edu.gn",
    "colors": {
        "primary": "#0E7F3F",
        "secondary": "#7EBE44",
        "dark": "#231F20",
        "light": "#FFFFFF",
    },
}
