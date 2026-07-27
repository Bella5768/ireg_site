"""Modeles Projets de recherche (MF06)."""
from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _


from apps.core.models import TimeStampedModel


class ProjectStatus(models.TextChoices):
    """Statuts de projet (§MF06)."""
    PREPARATION = "preparation", _("En preparation")
    EN_COURS = "en_cours", _("En cours")
    TERMINE = "termine", _("Termine")
    SUSPENDU = "suspendu", _("Suspendu")


class Project(TimeStampedModel):
    """Projet de recherche avec localisation GPS (RGPRJ01-05)."""

    title = models.CharField(_("Titre"), max_length=300)
    slug = models.SlugField(_("Slug"), max_length=320, unique=True, blank=True)

    status = models.CharField(_("Statut"), max_length=20, choices=ProjectStatus.choices,
                             default=ProjectStatus.PREPARATION)

    description = models.TextField(_("Description scientifique"))
    objectives = models.TextField(_("Objectifs"), blank=True)
    results = models.TextField(_("Resultats"), blank=True)

    # Localisation (carte Leaflet)
    latitude = models.DecimalField(_("Latitude"), max_digits=9, decimal_places=6, blank=True, null=True)
    longitude = models.DecimalField(_("Longitude"), max_digits=9, decimal_places=6, blank=True, null=True)
    location_description = models.CharField(_("Description de la zone"), max_length=200, blank=True)

    # Rattachement
    department = models.ForeignKey(
        "departments.Department",
        on_delete=models.PROTECT,
        related_name="projects",
        verbose_name=_("Departement"),
    )
    laboratories = models.ManyToManyField(
        "departments.Laboratory",
        blank=True, related_name="projects",
        verbose_name=_("Laboratoires"),
    )
    partners = models.ManyToManyField(
        "partners.Partner",
        blank=True, related_name="projects",
        verbose_name=_("Partenaires"),
    )

    # Metadonnees
    start_date = models.DateField(_("Date de debut"), blank=True, null=True)
    end_date = models.DateField(_("Date de fin"), blank=True, null=True)
    budget = models.DecimalField(_("Budget (GNF)"), max_digits=18, decimal_places=0,
                                  blank=True, null=True)
    leader = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL, null=True, blank=True,
        related_name="projects_led",
        verbose_name=_("Chef de projet"),
    )

    is_featured = models.BooleanField(_("A la une (accueil)"), default=False)
    order = models.PositiveSmallIntegerField(_("Ordre"), default=0)
    image = models.ImageField(_("Image"), upload_to="projects/%Y/%m/", blank=True, null=True)

    class Meta:
        verbose_name = _("Projet")
        verbose_name_plural = _("Projets")
        ordering = ["order", "-created_at"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["latitude", "longitude"]),
        ]

    def __str__(self) -> str:
        return self.title[:80]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:320]
            slug = base
            counter = 1
            while Project.objects.exclude(pk=self.pk).filter(slug=slug).exists():
                slug = f"{base}-{counter}"[:320]
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        return reverse("projects:detail", kwargs={"slug": self.slug})
