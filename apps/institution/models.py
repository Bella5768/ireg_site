"""Modeles Institution : historique, gouvernance, decrets, documents (MF02)."""
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.core.models import TimeStampedModel


class Decret(TimeStampedModel):
    """Decret ou texte reglementaire fondateur (MF02)."""

    reference = models.CharField(_("Reference"), max_length=100, unique=True,
                                 help_text="Ex : D/2024/0134/PRG/CNRD/SGG")
    title = models.CharField(_("Titre"), max_length=300)
    date_signature = models.DateField(_("Date de signature"))
    summary = models.TextField(_("Resume"), blank=True)
    pdf = models.FileField(_("Fichier PDF"), upload_to="decrets/%Y/", blank=True, null=True)
    order = models.PositiveSmallIntegerField(_("Ordre d'affichage"), default=0)

    class Meta:
        verbose_name = _("Decret")
        verbose_name_plural = _("Decrets")
        ordering = ["order", "-date_signature"]

    def __str__(self) -> str:
        return f"{self.reference} - {self.title[:60]}"


class HistoryEntry(TimeStampedModel):
    """Etape de la frise historique (fusion CERE/CREGED/MAB/HNG, etc.)."""

    year = models.PositiveSmallIntegerField(_("Annee"))
    date_precision = models.CharField(
        _("Date precise"), max_length=50, blank=True,
        help_text="Ex : 05 juillet 2024",
    )
    title = models.CharField(_("Titre"), max_length=200)
    description = models.TextField(_("Description"))
    icon = models.CharField(_("Icone Bootstrap"), max_length=50, blank=True,
                            help_text="Ex : bi-building, bi-award")

    class Meta:
        verbose_name = _("Etape historique")
        verbose_name_plural = _("Historique")
        ordering = ["year"]

    def __str__(self) -> str:
        return f"{self.year} - {self.title}"


class GovernanceMember(TimeStampedModel):
    """Membre de la Direction Generale ou d'un conseil (§4.1 CDC)."""

    class Body(models.TextChoices):
        DIRECTION = "direction", _("Direction Generale")
        CA = "ca", _("Conseil d'Administration")
        CS = "cs", _("Conseil Scientifique")
        APPUI = "appui", _("Service d'appui")

    full_name = models.CharField(_("Nom complet"), max_length=150)
    title = models.CharField(_("Titre / grade"), max_length=50, blank=True,
                             help_text="Ex : Dr, Dre, Pr")
    role = models.CharField(_("Fonction"), max_length=200,
                            help_text="Ex : Directeur General, Secretaire Scientifique")
    matricule = models.CharField(_("Matricule"), max_length=20, blank=True)
    body = models.CharField(_("Instance"), max_length=20, choices=Body.choices, default=Body.DIRECTION)
    photo = models.ImageField(_("Photo"), upload_to="governance/", blank=True, null=True)
    bio = models.TextField(_("Biographie courte"), blank=True)
    email = models.EmailField(_("Email"), blank=True)
    order = models.PositiveSmallIntegerField(_("Ordre"), default=0)
    is_active = models.BooleanField(_("En fonction"), default=True)

    class Meta:
        verbose_name = _("Membre de la gouvernance")
        verbose_name_plural = _("Gouvernance")
        ordering = ["body", "order", "full_name"]

    def __str__(self) -> str:
        return f"{self.title} {self.full_name} - {self.role}".strip()


class InstitutionalDocument(TimeStampedModel):
    """Plan strategique, rapport d'activite, etc. (MF02)."""

    class DocType(models.TextChoices):
        PLAN = "plan", _("Plan strategique")
        RAPPORT = "rapport", _("Rapport d'activite")
        REGLEMENT = "reglement", _("Reglement interieur")
        AUTRE = "autre", _("Autre")

    title = models.CharField(_("Titre"), max_length=300)
    doc_type = models.CharField(_("Type"), max_length=20, choices=DocType.choices)
    year = models.PositiveSmallIntegerField(_("Annee"), blank=True, null=True)
    description = models.TextField(_("Description"), blank=True)
    pdf = models.FileField(_("Fichier PDF"), upload_to="institutional/%Y/")
    order = models.PositiveSmallIntegerField(_("Ordre"), default=0)

    class Meta:
        verbose_name = _("Document institutionnel")
        verbose_name_plural = _("Documents institutionnels")
        ordering = ["order", "-year"]

    def __str__(self) -> str:
        return self.title
