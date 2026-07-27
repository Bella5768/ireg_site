"""Tags et filtres specifiques aux templates du back-office."""
from django import template

register = template.Library()


@register.filter
def mgattr(obj, attr):
    """Recupere un attribut/methode sur un objet avec gestion des methodes."""
    if not obj or not attr:
        return "-"
    value = getattr(obj, attr, None)
    if callable(value):
        try:
            value = value()
        except Exception:
            value = "-"
    return value if value is not None else "-"
