"""Modeles Bibliotheque numerique (MF08)."""
from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

from apps.core.models import TimeStampedModel


class DocType(models.TextChoices):
    """Types de documents acceptes (§MF08)."""
    PDF = "pdf", _("PDF")
    DOCX = "docx", _("DOCX")
    XLSX = "xlsx", _("XLSX")
    PPT = "ppt", _("PPT / PPTX")
    ZIP = "zip", _("ZIP")
    IMAGE = "image", _("Image")


class DocCategory(models.TextChoices):
    """Categories de documents."""
    RAPPORT = "rapport", _("Rapport")
    PUBLICATION = "publication", _("Publication")
    DECRET = "decret", _("Decret / texte reglementaire")
    DONNEES = "donnees", _("Donnees")
    PRESENTATION = "presentation", _("Presentation")
    AUTRE = "autre", _("Autre")


class Document(TimeStampedModel):
    """Document de la bibliotheque numerique (RGBIB01-05)."""

    title = models.CharField(_("Titre"), max_length=300)
    slug = models.SlugField(_("Slug"), max_length=320, unique=True, blank=True)

    doc_type = models.CharField(_("Type"), max_length=10, choices=DocType.choices)
    category = models.CharField(_("Categorie"), max_length=30, choices=DocCategory.choices)

    description = models.TextField(_("Description"), blank=True)
    author = models.CharField(_("Auteur / source"), max_length=200, blank=True)
    year = models.PositiveSmallIntegerField(_("Annee"), blank=True, null=True)

    file = models.FileField(_("Fichier"), upload_to="library/%Y/%m/")
    file_size = models.PositiveIntegerField(_("Taille (octets)"), blank=True, null=True)

    # Metadonnees recherche
    keywords = models.CharField(_("Mots-cles"), max_length=500, blank=True,
                                help_text="Separes par des virgules")

    is_public = models.BooleanField(_("Public (acces libre)"), default=True)
    download_count = models.PositiveIntegerField(_("Telechargements"), default=0)

    class Meta:
        verbose_name = _("Document")
        verbose_name_plural = _("Bibliotheque")
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["category", "year"]),
            models.Index(fields=["doc_type"]),
        ]

    def __str__(self) -> str:
        return self.title[:80]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:320]
            slug = base
            counter = 1
            while Document.objects.exclude(pk=self.pk).filter(slug=slug).exists():
                slug = f"{base}-{counter}"[:320]
                counter += 1
            self.slug = slug
        if self.file:
            self.file_size = self.file.size
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        return reverse("library:detail", kwargs={"slug": self.slug})
