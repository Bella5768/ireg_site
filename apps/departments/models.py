"""Modeles Departements et Laboratoires (MF03, MF04).

Structure institutionnelle IREG :
  - 5 departements de recherche (MREE, BAT, GD, MAB, HNG)
  - 10 laboratoires rattaches (LESE, LCE, LGE, LTUB, LVD, LBPBF, LCB, LAP2D, LBE, LCEV)
"""
from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

from apps.core.models import TimeStampedModel


class Department(TimeStampedModel):
    """Departement de recherche (MF03)."""

    code = models.CharField(_("Sigle"), max_length=10, unique=True,
                            help_text="Ex : MREE, BAT, GD, MAB, HNG")
    name = models.CharField(_("Nom complet"), max_length=200)
    slug = models.SlugField(_("Slug"), max_length=220, unique=True, blank=True)
    domain = models.CharField(_("Domaine"), max_length=200,
                              help_text="Ex : Biodiversite, cartographie")

    description = models.TextField(_("Presentation scientifique"),
                                   help_text="Editeur riche - missions et axes")
    axes = models.TextField(_("Axes de recherche"), blank=True,
                            help_text="Un axe par ligne")

    image = models.ImageField(_("Photo de couverture"), upload_to="departments/",
                              blank=True, null=True, help_text="Ratio 16/9 - WebP recommande")
    color = models.CharField(_("Couleur (hex)"), max_length=7, default="#0E7F3F",
                             help_text="Marqueur sur la carte des projets (RGPRJ03)")
    icon = models.CharField(_("Icone Bootstrap"), max_length=50, blank=True)

    # Responsable (chef de departement)
    head = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL, null=True, blank=True,
        related_name="departments_headed",
        verbose_name=_("Chef de departement"),
    )
    head_name_override = models.CharField(
        _("Nom du chef (si non compte)"), max_length=150, blank=True,
        help_text="A utiliser si le chef n'a pas encore de compte utilisateur",
    )

    is_active = models.BooleanField(_("Actif"), default=True)
    order = models.PositiveSmallIntegerField(_("Ordre"), default=0)

    class Meta:
        verbose_name = _("Departement")
        verbose_name_plural = _("Departements")
        ordering = ["order", "code"]

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.code)
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        return reverse("departments:detail", kwargs={"slug": self.slug})

    @property
    def display_head(self) -> str:
        if self.head:
            return str(self.head)
        return self.head_name_override or "-"


class Laboratory(TimeStampedModel):
    """Laboratoire de recherche (MF04). Un laboratoire = un et un seul departement (RGLAB01)."""

    code = models.CharField(_("Sigle"), max_length=15, unique=True,
                            help_text="Ex : LESE, LCE, LGE...")
    name = models.CharField(_("Nom complet"), max_length=250)
    slug = models.SlugField(_("Slug"), max_length=260, unique=True, blank=True)

    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,             # RGLAB03 (approximatif : on protege aussi le dept)
        related_name="laboratories",
        verbose_name=_("Departement"),
    )

    description = models.TextField(_("Description scientifique"))
    research_areas = models.TextField(_("Themes de recherche"), blank=True)
    equipments = models.TextField(_("Equipements disponibles"), blank=True,
                                  help_text="Un equipement par ligne")

    image = models.ImageField(_("Photo"), upload_to="laboratories/",
                              blank=True, null=True)

    head = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL, null=True, blank=True,
        related_name="laboratories_headed",
        verbose_name=_("Responsable"),
    )
    researchers = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True, related_name="laboratories",
        verbose_name=_("Chercheurs associes"),   # RGLAB02
    )

    is_active = models.BooleanField(_("Actif"), default=True)
    order = models.PositiveSmallIntegerField(_("Ordre"), default=0)

    class Meta:
        verbose_name = _("Laboratoire")
        verbose_name_plural = _("Laboratoires")
        ordering = ["department__order", "order", "code"]

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.code)
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        return reverse("departments:laboratory_detail", kwargs={"slug": self.slug})


class Service(TimeStampedModel):
    """Service rattaché à un département et/ou un laboratoire."""

    code = models.CharField(_("Sigle"), max_length=15, unique=True,
                            help_text="Ex : SENV, SBIO...")
    name = models.CharField(_("Nom complet"), max_length=250)
    slug = models.SlugField(_("Slug"), max_length=260, unique=True, blank=True)

    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name="services",
        verbose_name=_("Departement"),
    )
    laboratory = models.ForeignKey(
        Laboratory,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="services",
        verbose_name=_("Laboratoire"),
    )

    description = models.TextField(_("Description"), blank=True)
    image = models.ImageField(_("Photo"), upload_to="services/",
                              blank=True, null=True)

    head = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL, null=True, blank=True,
        related_name="services_headed",
        verbose_name=_("Responsable"),
    )

    is_active = models.BooleanField(_("Actif"), default=True)
    order = models.PositiveSmallIntegerField(_("Ordre"), default=0)

    class Meta:
        verbose_name = _("Service")
        verbose_name_plural = _("Services")
        ordering = ["department__order", "order", "code"]

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.code)
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        return reverse("departments:service_detail", kwargs={"slug": self.slug})
