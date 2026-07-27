"""Modeles Actualites (MF07)."""
from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

from apps.core.models import TimeStampedModel, PublicationStatus


class NewsCategory(models.TextChoices):
    """Categories d'actualites."""
    RECHERCHE = "recherche", _("Recherche")
    INSTITUTIONNEL = "institutionnel", _("Institutionnel")
    FORMATION = "formation", _("Formation")
    EVENEMENT = "evenement", _("Evenement")
    PARTENARIAT = "partenariat", _("Partenariat")


class Article(TimeStampedModel):
    """Article d'actualite (RGACT01-07)."""

    title = models.CharField(_("Titre"), max_length=300)
    slug = models.SlugField(_("Slug"), max_length=320, unique=True, blank=True)

    category = models.CharField(_("Categorie"), max_length=30, choices=NewsCategory.choices)
    excerpt = models.CharField(_("Extrait"), max_length=300, blank=True,
                               help_text="Affiche sur la liste d'articles")
    content = models.TextField(_("Contenu"), help_text="Editeur riche (TipTap)")

    image = models.ImageField(_("Photo a la une"), upload_to="news/%Y/%m/",
                              help_text="Ratio 16/9 - recadrage automatique")

    # Auteur
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL, null=True, blank=True,
        related_name="articles",
        verbose_name=_("Auteur"),
    )
    author_name_override = models.CharField(
        _("Nom de l'auteur (si non compte)"), max_length=150, blank=True,
    )

    # Workflow editorial
    status = models.CharField(_("Statut"), max_length=20, choices=PublicationStatus.choices,
                             default=PublicationStatus.DRAFT)
    published_at = models.DateTimeField(_("Date de publication"), blank=True, null=True)

    # Planification (RGACT03)
    scheduled_at = models.DateTimeField(_("Planifie pour"), blank=True, null=True)

    # SEO
    meta_title = models.CharField(_("Meta title"), max_length=70, blank=True)
    meta_description = models.CharField(_("Meta description"), max_length=160, blank=True)

    class Meta:
        verbose_name = _("Article")
        verbose_name_plural = _("Actualites")
        ordering = ["-published_at", "-created_at"]
        indexes = [
            models.Index(fields=["status", "-published_at"]),
            models.Index(fields=["category"]),
        ]

    def __str__(self) -> str:
        return self.title[:80]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:320]
            slug = base
            counter = 1
            while Article.objects.exclude(pk=self.pk).filter(slug=slug).exists():
                slug = f"{base}-{counter}"[:320]
                counter += 1
            self.slug = slug
        if self.status == PublicationStatus.PUBLISHED and not self.published_at:
            from django.utils import timezone
            self.published_at = timezone.now()
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        return reverse("news:detail", kwargs={"slug": self.slug})

    @property
    def display_author(self) -> str:
        if self.author:
            return str(self.author)
        return self.author_name_override or "-"
