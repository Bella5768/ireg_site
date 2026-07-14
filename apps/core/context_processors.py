"""Contexte global disponible dans tous les templates."""
from django.conf import settings


def site_context(request):
    """Injecte les infos institutionnelles + palette dans chaque page."""
    return {
        "SITE": settings.IREG_SITE,
        "COLORS": settings.IREG_SITE["colors"],
        "LANGUAGES": settings.LANGUAGES,
        "SITE_HCAPTCHA_KEY": settings.HCAPTCHA_SITE_KEY,
    }
