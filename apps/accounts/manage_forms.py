"""Formulaires du back-office complet IREG (packoffice).

Un ModelForm par type de contenu geré depuis /manage/.
Les widgets appliquent les classes Bootstrap pour un rendu homogene.
"""
from django import forms

from apps.contact.models import ContactRequest
from apps.departments.models import Department, Laboratory, Service
from apps.events.models import Event
from apps.institution.models import (
    Decret,
    GovernanceMember,
    HistoryEntry,
    InstitutionalDocument,
)
from apps.library.models import Document
from apps.partners.models import Partner
from apps.projects.models import Project
from apps.publications.models import Publication
from apps.accounts.models import User

_TXT = {"class": "form-control"}
_SEL = {"class": "form-select"}
_CHK = {"class": "form-check-input"}


def _apply_bootstrap(form):
    """Applique les classes Bootstrap par defaut a tous les champs."""
    for field in form.fields.values():
        widget = field.widget
        if isinstance(widget, (forms.CheckboxInput,)):
            widget.attrs.setdefault("class", "form-check-input")
        elif isinstance(widget, (forms.Select, forms.SelectMultiple)):
            widget.attrs.setdefault("class", "form-select")
        else:
            existing = widget.attrs.get("class", "")
            if "form-control" not in existing:
                widget.attrs["class"] = (existing + " form-control").strip()


class BootstrapModelForm(forms.ModelForm):
    """ModelForm de base qui applique automatiquement le style Bootstrap."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _apply_bootstrap(self)


# ============================================================
#  Publications
# ============================================================
class PublicationForm(BootstrapModelForm):
    class Meta:
        model = Publication
        fields = [
            "title", "pub_type", "authors", "journal", "year", "doi",
            "volume", "issue", "pages", "department", "laboratory",
            "abstract", "keywords", "pdf", "status",
        ]
        widgets = {
            "authors": forms.Textarea(attrs={"rows": 3}),
            "abstract": forms.Textarea(attrs={"rows": 4}),
        }


# ============================================================
#  Projets
# ============================================================
class ProjectForm(BootstrapModelForm):
    class Meta:
        model = Project
        fields = [
            "title", "status", "image", "description", "objectives", "results",
            "latitude", "longitude", "location_description",
            "department", "laboratories", "partners",
            "start_date", "end_date", "budget", "leader",
            "is_featured", "order",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "objectives": forms.Textarea(attrs={"rows": 3}),
            "results": forms.Textarea(attrs={"rows": 3}),
            "start_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "end_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "laboratories": forms.SelectMultiple(attrs={"size": 5}),
            "partners": forms.SelectMultiple(attrs={"size": 5}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in ("start_date", "end_date"):
            self.fields[f].input_formats = ["%Y-%m-%d"]


# ============================================================
#  Evenements
# ============================================================
class EventForm(BootstrapModelForm):
    class Meta:
        model = Event
        fields = [
            "title", "event_type", "description", "location",
            "start_at", "end_at", "is_all_day",
            "registration_url", "max_participants", "is_registration_open",
            "image", "is_published", "order",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "start_at": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
            "end_at": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in ("start_at", "end_at"):
            self.fields[f].input_formats = ["%Y-%m-%dT%H:%M"]


# ============================================================
#  Bibliotheque (Documents)
# ============================================================
class DocumentForm(BootstrapModelForm):
    class Meta:
        model = Document
        fields = [
            "title", "doc_type", "category", "description",
            "author", "year", "file", "keywords", "is_public",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
        }


# ============================================================
#  Partenaires
# ============================================================
class PartnerForm(BootstrapModelForm):
    class Meta:
        model = Partner
        fields = [
            "name", "category", "country", "logo",
            "short_description", "description", "website",
            "is_featured", "is_active", "order",
        ]
        widgets = {
            "short_description": forms.Textarea(attrs={"rows": 2}),
            "description": forms.Textarea(attrs={"rows": 4}),
        }


# ============================================================
#  Departements
# ============================================================
class DepartmentForm(BootstrapModelForm):
    class Meta:
        model = Department
        fields = [
            "code", "name", "domain", "description", "axes",
            "image", "color", "icon", "head", "head_name_override",
            "is_active", "order",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "axes": forms.Textarea(attrs={"rows": 3}),
            "color": forms.TextInput(attrs={"type": "color"}),
        }


# ============================================================
#  Laboratoires
# ============================================================
class LaboratoryForm(BootstrapModelForm):
    class Meta:
        model = Laboratory
        fields = [
            "code", "name", "department", "description",
            "research_areas", "equipments", "image",
            "head", "researchers", "is_active", "order",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "research_areas": forms.Textarea(attrs={"rows": 3}),
            "equipments": forms.Textarea(attrs={"rows": 3}),
            "researchers": forms.SelectMultiple(attrs={"size": 5}),
        }


# ============================================================
#  Services
# ============================================================
class ServiceForm(BootstrapModelForm):
    class Meta:
        model = Service
        fields = [
            "code", "name", "department", "laboratory",
            "description", "image", "head",
            "is_active", "order",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
        }


# ============================================================
#  Gouvernance
# ============================================================
class GovernanceMemberForm(BootstrapModelForm):
    class Meta:
        model = GovernanceMember
        fields = [
            "full_name", "title", "role", "matricule",
            "body", "photo", "bio", "email", "order", "is_active",
        ]
        widgets = {
            "bio": forms.Textarea(attrs={"rows": 3}),
        }


# ============================================================
#  Historique
# ============================================================
class HistoryEntryForm(BootstrapModelForm):
    class Meta:
        model = HistoryEntry
        fields = ["year", "date_precision", "title", "description", "icon"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
        }


# ============================================================
#  Decrets
# ============================================================
class DecretForm(BootstrapModelForm):
    class Meta:
        model = Decret
        fields = ["reference", "title", "date_signature", "summary", "pdf", "order"]
        widgets = {
            "date_signature": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "summary": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["date_signature"].input_formats = ["%Y-%m-%d"]


# ============================================================
#  Documents institutionnels
# ============================================================
class InstitutionalDocumentForm(BootstrapModelForm):
    class Meta:
        model = InstitutionalDocument
        fields = ["title", "doc_type", "year", "description", "pdf", "order"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
        }


# ============================================================
#  Utilisateurs
# ============================================================
class UserForm(BootstrapModelForm):
    class Meta:
        model = User
        fields = [
            "email", "first_name", "last_name", "title", "matricule",
            "phone", "avatar", "bio", "role", "is_active", "is_staff",
        ]
        widgets = {
            "bio": forms.Textarea(attrs={"rows": 3}),
        }


# ============================================================
#  Messages de contact (edition limitee : statut lu/archive)
# ============================================================
class ContactRequestForm(BootstrapModelForm):
    class Meta:
        model = ContactRequest
        fields = ["is_read", "is_archived"]
