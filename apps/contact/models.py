"""Modeles Contact (MF10)."""
from django.db import models
from django.utils.translation import gettext_lazy as _


class ContactRequest(models.Model):
    """Message formulaire de contact (RGCON01-06)."""

    class RequestType(models.TextChoices):
        INFORMATION = "information", _("Information")
        PARTENARIAT = "partenariat", _("Partenariat")
        STAGE = "stage", _("Stage")
        MEDIA = "media", _("Presse / Media")

    full_name = models.CharField(_("Nom complet"), max_length=100)
    organisation = models.CharField(_("Organisation"), max_length=100, blank=True)
    email = models.EmailField(_("Adresse email"))
    request_type = models.CharField(_("Type de demande"), max_length=30, choices=RequestType.choices)
    message = models.TextField(_("Message"))

    # hCaptcha (stocke la reponse pour verification cote serveur)
    captcha_token = models.CharField(_("Token hCaptcha"), max_length=200, blank=True)
    captcha_score = models.FloatField(_("Score hCaptcha"), blank=True, null=True)

    ip_address = models.GenericIPAddressField(_("Adresse IP"), blank=True, null=True)
    user_agent = models.CharField(_("User agent"), max_length=300, blank=True)

    created_at = models.DateTimeField(_("Recu le"), auto_now_add=True)

    # Workflow admin
    is_read = models.BooleanField(_("Lu"), default=False)
    is_archived = models.BooleanField(_("Archive"), default=False)

    class Meta:
        verbose_name = _("Message de contact")
        verbose_name_plural = _("Messages de contact")
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.full_name} - {self.request_type}"
