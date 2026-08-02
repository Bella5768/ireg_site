"""Tags de gabarit pour la bascule de langue.

Django fournit `set_language`, mais sa redirection s'appuie sur `translate_url`,
qui resout l'URL avec la langue *actuellement active*. Avec
`i18n_patterns(prefix_default_language=True)`, le prefixe de langue ne peut etre
resolu que pour la langue active : si le cookie de langue et le prefixe de l'URL
divergent, la resolution echoue et l'utilisateur reste sur la langue precedente.

On calcule donc l'URL cible ici, de facon deterministe, en substituant le
prefixe de langue.
"""
from django import template
from django.conf import settings

register = template.Library()


def language_codes() -> list[str]:
    return [code for code, _name in settings.LANGUAGES]


def switch_language_prefix(path: str, lang_code: str) -> str:
    """Retourne `path` avec le prefixe de langue remplace par `lang_code`.

    >>> switch_language_prefix("/fr/partenaires/", "en")
    '/en/partenaires/'
    >>> switch_language_prefix("/en/agenda/?page=2", "fr")
    '/fr/agenda/?page=2'
    >>> switch_language_prefix("/", "en")
    '/en/'
    """
    if not path.startswith("/"):
        path = "/" + path

    segments = path.split("/", 2)
    if len(segments) >= 2 and segments[1] in language_codes():
        segments[1] = lang_code
        return "/".join(segments)

    return f"/{lang_code}{path}"


@register.simple_tag(takes_context=True)
def language_url(context, lang_code: str) -> str:
    """URL de la page courante dans la langue `lang_code`."""
    request = context.get("request")
    if request is None:
        return f"/{lang_code}/"
    return switch_language_prefix(request.get_full_path(), lang_code)
