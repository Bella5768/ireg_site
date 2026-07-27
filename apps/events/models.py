"""Modeles Evenements / Agenda (MF07)."""
from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

from apps.core.models import TimeStampedModel


class EventType(models.TextChoices):
    """Types d'evenements."""
    CONFERENCE = "conference", _("Conference")
    COLLOQUE = "colloque", _("Colloque")
    FORMATION = "formation", _("Formation")
    SOUTENANCE = "soutenance", _("Soutenance")
    SEMINAIRE = "seminaire", _("Seminaire")
    AUTRE = "autre", _("Autre")


class Event(TimeStampedModel):
    """Evenement scientifique (agenda)."""

    title = models.CharField(_("Titre"), max_length=300)
    slug = models.SlugField(_("Slug"), max_length=320, unique=True, blank=True)

    event_type = models.CharField(_("Type"), max_length=30, choices=EventType.choices)
    description = models.TextField(_("Description"))
    location = models.CharField(_("Lieu"), max_length=300, blank=True)

    start_at = models.DateTimeField(_("Debut"))
    end_at = models.DateTimeField(_("Fin"))
    is_all_day = models.BooleanField(_("Toute la journee"), default=False)

    # Inscription
    registration_url = models.URLField(_("Lien inscription"), blank=True)
    max_participants = models.PositiveSmallIntegerField(_("Max participants"), blank=True, null=True)
    is_registration_open = models.BooleanField(_("Inscriptions ouvertes"), default=False)

    image = models.ImageField(_("Image"), upload_to="events/%Y/%m/", blank=True, null=True)

    is_published = models.BooleanField(_("Publie"), default=True)
    order = models.PositiveSmallIntegerField(_("Ordre"), default=0)

    class Meta:
        verbose_name = _("Evenement")
        verbose_name_plural = _("Evenements")
        ordering = ["start_at"]

    def __str__(self) -> str:
        return self.title[:80]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:320]
            slug = base
            counter = 1
            while Event.objects.exclude(pk=self.pk).filter(slug=slug).exists():
                slug = f"{base}-{counter}"[:320]
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        return reverse("events:detail", kwargs={"slug": self.slug})
