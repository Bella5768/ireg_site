"""Tests de non-regression sur l'internationalisation (FR/EN).

Note : le rendu complet de page via self.client n'est pas teste ici car le
client de test de Django (copie du contexte de gabarit) est incompatible avec
Python 3.14. On teste donc les catalogues de traduction et la redirection de
set_language, qui couvrent les deux causes reelles du bug.
"""
from django.conf import settings
from django.test import TestCase
from django.urls import reverse
from django.utils import translation

from apps.core.templatetags.ireg_i18n import switch_language_prefix


class TranslationCatalogTests(TestCase):
    """Les catalogues .mo doivent fournir des traductions distinctes."""

    def test_french_returns_source_strings(self):
        with translation.override("fr"):
            self.assertEqual(translation.gettext("Nos partenaires"), "Nos partenaires")
            self.assertEqual(translation.gettext("Accueil"), "Accueil")

    def test_english_returns_translated_strings(self):
        with translation.override("en"):
            self.assertEqual(translation.gettext("Nos partenaires"), "Our partners")
            self.assertEqual(translation.gettext("Accueil"), "Home")
            self.assertEqual(translation.gettext("Actualités"), "News")


class SwitchLanguagePrefixTests(TestCase):
    """Le tag language_url doit substituer le prefixe de langue de facon sure."""

    def test_swaps_prefix_fr_to_en(self):
        self.assertEqual(switch_language_prefix("/fr/partenaires/", "en"), "/en/partenaires/")

    def test_swaps_prefix_en_to_fr(self):
        self.assertEqual(switch_language_prefix("/en/", "fr"), "/fr/")

    def test_preserves_query_string(self):
        self.assertEqual(
            switch_language_prefix("/en/agenda/?page=2", "fr"), "/fr/agenda/?page=2"
        )

    def test_prepends_prefix_when_absent(self):
        self.assertEqual(switch_language_prefix("/", "en"), "/en/")


class SetLanguageTests(TestCase):
    """La vue set_language doit rediriger vers l'URL prefixee de la langue choisie."""

    def test_switch_to_english_redirects_to_en_prefix(self):
        response = self.client.post(
            reverse("set_language"),
            {"language": "en", "next": "/fr/"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            response["Location"].startswith("/en/"),
            msg=f"Redirection inattendue : {response['Location']}",
        )

    def test_switch_to_french_redirects_to_fr_prefix(self):
        """Bascule EN -> FR avec le `next` calcule par le tag language_url.

        Cas critique : cookie de langue divergent du prefixe d'URL (scenario
        qui echouait avec next=/en/ brut, car translate_url ne resolvait pas
        le prefixe d'une langue non active).
        """
        next_url = switch_language_prefix("/en/", "fr")
        response = self.client.post(
            reverse("set_language"),
            {"language": "fr", "next": next_url},
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            response["Location"].startswith("/fr/"),
            msg=f"Redirection inattendue : {response['Location']}",
        )

    def test_language_cookie_is_set(self):
        response = self.client.post(
            reverse("set_language"),
            {"language": "en", "next": "/fr/"},
        )
        self.assertIn(settings.LANGUAGE_COOKIE_NAME, response.cookies)
        self.assertEqual(
            response.cookies[settings.LANGUAGE_COOKIE_NAME].value, "en"
        )

    def test_switch_keeps_inner_path(self):
        next_url = switch_language_prefix("/fr/partenaires/", "en")
        response = self.client.post(
            reverse("set_language"),
            {"language": "en", "next": next_url},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/en/partenaires/")

    def test_switch_back_to_french_with_english_cookie(self):
        """Aller-retour complet FR -> EN -> FR (cookie anglais actif)."""
        self.client.post(
            reverse("set_language"),
            {"language": "en", "next": switch_language_prefix("/fr/", "en")},
        )
        response = self.client.post(
            reverse("set_language"),
            {"language": "fr", "next": switch_language_prefix("/en/", "fr")},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/fr/")
        self.assertEqual(
            response.cookies[settings.LANGUAGE_COOKIE_NAME].value, "fr"
        )
