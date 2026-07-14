"""Journal d'audit (§7.5 - RGUSR05).

Trace user_id, action, entity_type, entity_id, ip, timestamp pour
chaque evenement sensible (connexion, publication, modification,
suppression, upload).
"""
from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class ActionType(models.TextChoices):
    LOGIN = "login", _("Connexion")
    LOGOUT = "logout", _("Deconnexion")
    LOGIN_FAILED = "login_failed", _("Echec de connexion")
    CREATE = "create", _("Creation")
    UPDATE = "update", _("Modification")
    DELETE = "delete", _("Suppression")
    PUBLISH = "publish", _("Publication")
    UPLOAD = "upload", _("Upload")
    DOWNLOAD = "download", _("Telechargement")


class AuditLog(models.Model):
    """Trace horodatee des actions utilisateur."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
        verbose_name=_("Utilisateur"),
    )
    action = models.CharField(_("Action"), max_length=30, choices=ActionType.choices)
    entity_type = models.CharField(_("Type d'entite"), max_length=100, blank=True)
    entity_id = models.CharField(_("Identifiant"), max_length=100, blank=True)
    description = models.TextField(_("Description"), blank=True)

    ip_address = models.GenericIPAddressField(_("Adresse IP"), null=True, blank=True)
    user_agent = models.CharField(_("User agent"), max_length=300, blank=True)
    path = models.CharField(_("URL"), max_length=500, blank=True)
    method = models.CharField(_("Methode HTTP"), max_length=10, blank=True)

    timestamp = models.DateTimeField(_("Horodatage"), auto_now_add=True, db_index=True)

    class Meta:
        verbose_name = _("Journal d'audit")
        verbose_name_plural = _("Journaux d'audit")
        ordering = ["-timestamp"]
        indexes = [
            models.Index(fields=["action", "-timestamp"]),
            models.Index(fields=["entity_type", "entity_id"]),
        ]

    def __str__(self) -> str:
        who = self.user.email if self.user else "anonyme"
        return f"[{self.timestamp:%Y-%m-%d %H:%M}] {who} - {self.action}"
