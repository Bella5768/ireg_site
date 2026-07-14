"""Modele utilisateur IREG + RBAC 6 roles (§4.3 spec fonctionnelles)."""
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils.translation import gettext_lazy as _


class Role(models.TextChoices):
    """6 roles definis dans le cahier des charges (§6.2)."""

    SUPER_ADMIN = "super_admin", _("Super Admin")
    ADMINISTRATION = "administration", _("Administration")
    COMMUNICATION = "communication", _("Communication")
    CHERCHEUR = "chercheur", _("Chercheur")
    EDITEUR = "editeur", _("Editeur")
    VISITEUR_INTERNE = "visiteur_interne", _("Visiteur interne")


class UserManager(BaseUserManager):
    """Manager utilisant l'email comme identifiant."""

    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError("L'adresse email est obligatoire")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        extra_fields.setdefault("role", Role.VISITEUR_INTERNE)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", Role.SUPER_ADMIN)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Un superuser doit avoir is_staff=True")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Un superuser doit avoir is_superuser=True")
        return self._create_user(email, password, **extra_fields)


class User(AbstractUser):
    """Utilisateur IREG - authentification par email + role RBAC."""

    # On desactive le champ username : c'est l'email qui identifie
    username = None
    email = models.EmailField(_("Adresse email"), unique=True)

    # Identite
    first_name = models.CharField(_("Prenom"), max_length=100, blank=True)
    last_name = models.CharField(_("Nom"), max_length=100, blank=True)
    title = models.CharField(
        _("Titre / Grade"), max_length=50, blank=True,
        help_text="Dr, Pr, M., Mme, etc.",
    )
    matricule = models.CharField(
        _("Matricule"), max_length=20, blank=True,
        help_text="Matricule interne IREG (ex : 193314 P)",
    )
    phone = models.CharField(_("Telephone"), max_length=30, blank=True)
    avatar = models.ImageField(_("Avatar"), upload_to="avatars/", blank=True, null=True)
    bio = models.TextField(_("Biographie"), blank=True)

    # RBAC
    role = models.CharField(
        _("Role"),
        max_length=30,
        choices=Role.choices,
        default=Role.VISITEUR_INTERNE,
    )

    # 2FA (§RGAUTH04)
    two_factor_enabled = models.BooleanField(_("2FA active"), default=False)

    # Audit
    last_login_ip = models.GenericIPAddressField(_("Derniere IP"), blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS: list[str] = []

    objects = UserManager()

    class Meta:
        verbose_name = _("Utilisateur")
        verbose_name_plural = _("Utilisateurs")
        ordering = ["last_name", "first_name"]

    def __str__(self) -> str:
        full = f"{self.first_name} {self.last_name}".strip()
        return full or self.email

    # --- Raccourcis RBAC ---
    def has_role(self, *roles: str) -> bool:
        return self.role in roles

    @property
    def is_super_admin(self) -> bool:
        return self.role == Role.SUPER_ADMIN

    @property
    def is_admin_plus(self) -> bool:
        return self.role in {Role.SUPER_ADMIN, Role.ADMINISTRATION}

    @property
    def is_editor_plus(self) -> bool:
        return self.role in {Role.SUPER_ADMIN, Role.ADMINISTRATION, Role.EDITEUR}

    @property
    def is_researcher_plus(self) -> bool:
        return self.role in {
            Role.SUPER_ADMIN, Role.ADMINISTRATION,
            Role.EDITEUR, Role.CHERCHEUR,
        }

    @property
    def requires_2fa(self) -> bool:
        """RGAUTH04 - 2FA obligatoire pour Admin et Super Admin."""
        return self.role in {Role.SUPER_ADMIN, Role.ADMINISTRATION}
