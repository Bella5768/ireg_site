"""Modeles abstraits reutilisables (timestamps, statut de publication, etc.)."""
from django.db import models
from django.utils.translation import gettext_lazy as _


class TimeStampedModel(models.Model):
    """Ajoute created_at et updated_at automatiquement."""

    created_at = models.DateTimeField(_("Cree le"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Modifie le"), auto_now=True)

    class Meta:
        abstract = True
        ordering = ["-created_at"]


class PublicationStatus(models.TextChoices):
    """Workflow editorial standard (§MF07)."""

    DRAFT = "draft", _("Brouillon")
    REVIEW = "review", _("En revision")
    PUBLISHED = "published", _("Publie")
    ARCHIVED = "archived", _("Archive")
