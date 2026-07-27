"""Modeles Publications scientifiques (MF05)."""
from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

from apps.core.models import TimeStampedModel, PublicationStatus


class PubType(models.TextChoices):
    """6 types de publications (§MF05)."""
    ARTICLE = "article", _("Article")
    RAPPORT = "rapport", _("Rapport")
    LIVRE = "livre", _("Livre / chapitre")
    MEMOIRE = "memoire", _("Memoire de Master")
    THESE = "these", _("These de Doctorat")
    COMMUNICATION = "communication", _("Communication (colloque)")


class Publication(TimeStampedModel):
    """Publication scientifique (RGPUB01-07)."""

    title = models.CharField(_("Titre"), max_length=300)
    slug = models.SlugField(_("Slug"), max_length=320, unique=True, blank=True)

    pub_type = models.CharField(_("Type"), max_length=30, choices=PubType.choices)
    authors = models.TextField(_("Auteurs"), help_text="Un auteur par ligne. Separer par virgule si plusieurs pour une ligne.")
    journal = models.CharField(_("Revue / editeur"), max_length=200, blank=True,
                               help_text="Obligatoire pour type Article")
    year = models.PositiveSmallIntegerField(_("Annee"), help_text="Format YYYY")
    doi = models.URLField(_("DOI"), blank=True, help_text="https://doi.org/...")
    volume = models.CharField(_("Volume"), max_length=50, blank=True)
    issue = models.CharField(_("Numero"), max_length=50, blank=True)
    pages = models.CharField(_("Pages"), max_length=50, blank=True)

    department = models.ForeignKey(
        "departments.Department",
        on_delete=models.PROTECT,
        related_name="publications",
        verbose_name=_("Departement"),
    )
    laboratory = models.ForeignKey(
        "departments.Laboratory",
        on_delete=models.SET_NULL, null=True, blank=True,
        related_name="publications",
        verbose_name=_("Laboratoire"),
    )

    abstract = models.TextField(_("Resume"), blank=True)
    keywords = models.CharField(_("Mots-cles"), max_length=500, blank=True,
                                help_text="Separes par des virgules")
    pdf = models.FileField(_("Fichier PDF"), upload_to="publications/%Y/", blank=True, null=True)

    status = models.CharField(_("Statut"), max_length=20, choices=PublicationStatus.choices,
                             default=PublicationStatus.PUBLISHED)

    # Citation auto (APA) - calculee a la sauvegarde
    citation = models.TextField(_("Citation (APA)"), blank=True, editable=False)

    # Metadonnees admin
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL, null=True, blank=True,
        related_name="publications_created",
        verbose_name=_("Cree par"),
    )

    class Meta:
        verbose_name = _("Publication")
        verbose_name_plural = _("Publications")
        ordering = ["-year", "-created_at"]
        indexes = [
            models.Index(fields=["year", "pub_type"]),
            models.Index(fields=["status"]),
        ]

    def __str__(self) -> str:
        return self.title[:80]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:320]
            slug = base
            counter = 1
            while Publication.objects.exclude(pk=self.pk).filter(slug=slug).exists():
                slug = f"{base}-{counter}"[:320]
                counter += 1
            self.slug = slug
        self._generate_citation()
        super().save(*args, **kwargs)

    def _generate_citation(self):
        """Genere la citation APA (RGPUB07)."""
        parts = []
        # Auteurs
        authors = [a.strip() for a in self.authors.splitlines() if a.strip()]
        if authors:
            parts.append("; ".join(authors))
        # Annee
        parts.append(f"({self.year})")
        # Titre
        parts.append(self.title)
        # Source
        if self.journal:
            source = self.journal
            if self.volume:
                source += f", {self.volume}"
            if self.issue:
                source += f"({self.issue})"
            if self.pages:
                source += f", {self.pages}"
            parts.append(source)
        self.citation = ". ".join(parts) + "."

    def get_absolute_url(self) -> str:
        return reverse("publications:detail", kwargs={"slug": self.slug})
