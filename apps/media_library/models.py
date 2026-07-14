"""Modeles Mediatheque (MF-MED)."""
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.core.models import TimeStampedModel


class MediaType(models.TextChoices):
    """Types de medias."""
    IMAGE = "image", _("Image")
    VIDEO_EMBED = "video_embed", _("Video (embed)")
    DOCUMENT = "document", _("Document")


class Media(TimeStampedModel):
    """Fichier media ou video embed (TipTap, gallery, etc.)."""

    media_type = models.CharField(_("Type"), max_length=20, choices=MediaType.choices)

    # Pour images / documents
    file = models.FileField(_("Fichier"), upload_to="media/%Y/%m/", blank=True, null=True)
    original_filename = models.CharField(_("Nom original"), max_length=255, blank=True)
    file_size = models.PositiveIntegerField(_("Taille (octets)"), blank=True, null=True)
    width = models.PositiveSmallIntegerField(_("Largeur"), blank=True, null=True)
    height = models.PositiveSmallIntegerField(_("Hauteur"), blank=True, null=True)

    # Pour videos embed (YouTube/Vimeo)
    embed_url = models.URLField(_("URL embed"), blank=True)
    embed_id = models.CharField(_("ID video"), max_length=50, blank=True)

    title = models.CharField(_("Titre"), max_length=200, blank=True)
    description = models.TextField(_("Description"), blank=True)
    alt_text = models.CharField(_("Texte alternatif (accessibilite)"), max_length=200, blank=True)

    # Thumbnails generes (Sharp - Phase 5)
    thumbnail = models.ImageField(_("Thumbnail"), upload_to="media/thumbs/", blank=True, null=True)

    class Meta:
        verbose_name = _("Media")
        verbose_name_plural = _("Mediatheque")
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.title or self.original_filename or self.embed_url or "Media"
