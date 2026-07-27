"""Modeles Partenaires (MF09)."""
from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

from apps.core.models import TimeStampedModel


class PartnerCategory(models.TextChoices):
    """6 categories de partenaires (§MF09)."""
    INSTITUTIONNEL = "institutionnel", _("Institutionnel")
    UNIVERSITAIRE = "universitaire", _("Universitaire")
    ONG = "ong", _("ONG")
    INTERNATIONAL = "international", _("International")
    TECHNIQUE = "technique", _("Technique")
    FINANCIER = "financier", _("Financier")


class Partner(TimeStampedModel):
    """Partenaire national ou international (RGPAR01)."""

    name = models.CharField(_("Nom"), max_length=200)
    slug = models.SlugField(_("Slug"), max_length=220, unique=True, blank=True)
    category = models.CharField(_("Categorie"), max_length=30, choices=PartnerCategory.choices)
    country = models.CharField(_("Pays"), max_length=100, blank=True)
    logo = models.ImageField(_("Logo"), upload_to="partners/logos/", blank=True, null=True)
    short_description = models.CharField(_("Description courte"), max_length=280, blank=True)
    description = models.TextField(_("Description longue"), blank=True)
    website = models.URLField(_("Site web"), blank=True)

    is_featured = models.BooleanField(_("A la une (accueil)"), default=False)
    is_active = models.BooleanField(_("Actif"), default=True)
    order = models.PositiveSmallIntegerField(_("Ordre"), default=0)

    class Meta:
        verbose_name = _("Partenaire")
        verbose_name_plural = _("Partenaires")
        ordering = ["order", "name"]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name)[:220]
            slug = base
            counter = 1
            while Partner.objects.exclude(pk=self.pk).filter(slug=slug).exists():
                slug = f"{base}-{counter}"[:220]
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        return reverse("partners:detail", kwargs={"slug": self.slug})


class Convention(TimeStampedModel):
    """Convention ou protocole d'accord signe avec un partenaire (RGPAR02)."""

    partner = models.ForeignKey(
        Partner, on_delete=models.CASCADE,
        related_name="conventions", verbose_name=_("Partenaire"),
    )
    title = models.CharField(_("Titre / objet"), max_length=300)
    reference = models.CharField(_("Reference"), max_length=100, blank=True)
    signed_at = models.DateField(_("Date de signature"))
    expires_at = models.DateField(_("Date d'echeance"), blank=True, null=True)
    pdf = models.FileField(_("Document PDF"), upload_to="partners/conventions/%Y/",
                           blank=True, null=True)
    summary = models.TextField(_("Resume"), blank=True)

    class Meta:
        verbose_name = _("Convention")
        verbose_name_plural = _("Conventions")
        ordering = ["-signed_at"]

    def __str__(self) -> str:
        return f"{self.partner.name} - {self.title[:60]}"
