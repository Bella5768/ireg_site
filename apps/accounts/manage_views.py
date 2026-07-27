"""Vues du back-office complet IREG (packoffice).

Architecture generique : des CBV de base (list / create / update / delete)
qui sont declinees par type de contenu avec un minimum de configuration.
"""
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models.deletion import ProtectedError
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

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
from apps.news.models import Article
from apps.partners.models import Partner
from apps.projects.models import Project
from apps.publications.models import Publication
from apps.accounts.models import User

from . import manage_forms as mf


# ============================================================
#  Mixins de base
# ============================================================
class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Reserve l'acces au personnel (is_staff) connecte."""

    login_url = reverse_lazy("manage:login")

    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_staff

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return redirect(f"{self.login_url}?next={self.request.path}")
        return render(self.request, "manage/forbidden.html", status=403)


class ManageContextMixin:
    """Injecte les variables communes au back-office (sidebar active, compteur)."""

    mng_active = ""
    page_title = ""

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["mng_active"] = self.mng_active
        ctx["page_title"] = self.page_title
        ctx["mng_unread_count"] = ContactRequest.objects.filter(
            is_read=False, is_archived=False
        ).count()
        return ctx


class BaseListView(StaffRequiredMixin, ManageContextMixin, ListView):
    """Liste generique : affiche un tableau paginable."""

    template_name = "manage/list.html"
    context_object_name = "objects"
    paginate_by = 20

    # Config a definir par sous-classe
    columns = []          # [("Libelle", "attr_ou_methode"), ...]
    create_url = ""       # nom d'URL de creation
    edit_url = ""         # nom d'URL d'edition
    delete_url = ""       # nom d'URL de suppression
    object_label = ""     # libelle singulier
    object_label_plural = ""
    search_fields = []    # champs pour la recherche texte
    icon = "bi-collection"

    def get_queryset(self):
        qs = super().get_queryset()
        q = self.request.GET.get("q", "").strip()
        if q and self.search_fields:
            from django.db.models import Q
            cond = Q()
            for field in self.search_fields:
                cond |= Q(**{f"{field}__icontains": q})
            qs = qs.filter(cond)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            "columns": self.columns,
            "create_url": self.create_url,
            "edit_url": self.edit_url,
            "delete_url": self.delete_url,
            "object_label": self.object_label,
            "object_label_plural": self.object_label_plural,
            "search_query": self.request.GET.get("q", ""),
            "has_search": bool(self.search_fields),
            "list_icon": self.icon,
        })
        return ctx


class BaseCreateView(StaffRequiredMixin, ManageContextMixin, CreateView):
    template_name = "manage/form.html"
    object_label = ""
    cancel_url = ""

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["is_create"] = True
        ctx["object_label"] = self.object_label
        ctx["cancel_url"] = self.cancel_url
        return ctx

    def form_valid(self, form):
        messages.success(self.request, _("« %(label)s » créé avec succès.") % {"label": self.object_label})
        return super().form_valid(form)


class BaseUpdateView(StaffRequiredMixin, ManageContextMixin, UpdateView):
    template_name = "manage/form.html"
    object_label = ""
    cancel_url = ""

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["is_create"] = False
        ctx["object_label"] = self.object_label
        ctx["cancel_url"] = self.cancel_url
        return ctx

    def form_valid(self, form):
        messages.success(self.request, _("« %(label)s » mis à jour.") % {"label": self.object_label})
        return super().form_valid(form)


class BaseDeleteView(StaffRequiredMixin, ManageContextMixin, DeleteView):
    template_name = "manage/confirm_delete.html"
    object_label = ""

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["object_label"] = self.object_label
        return ctx

    def dispatch(self, request, *args, **kwargs):
        try:
            return super().dispatch(request, *args, **kwargs)
        except Http404:
            messages.info(
                request,
                _("Cet élément n'existe plus (il a probablement déjà été supprimé)."),
            )
            return redirect(self.success_url)

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
        except ProtectedError as exc:
            protected = ", ".join(str(o) for o in list(exc.protected_objects)[:5])
            messages.error(
                self.request,
                _("Impossible de supprimer « %(obj)s » : d'autres contenus y sont rattachés (%(refs)s). "
                  "Supprimez ou réaffectez d'abord ces contenus.") % {
                    "obj": self.object,
                    "refs": protected,
                },
            )
            return redirect(self.request.path)
        messages.success(self.request, _("« %(label)s » supprimé.") % {"label": self.object_label})
        return response


# ============================================================
#  PUBLICATIONS
# ============================================================
class PublicationList(BaseListView):
    model = Publication
    mng_active = "publications"
    page_title = _("Publications")
    object_label = _("Publication")
    object_label_plural = _("Publications")
    icon = "bi-journal-text"
    create_url = "manage:publication_create"
    edit_url = "manage:publication_edit"
    delete_url = "manage:publication_delete"
    search_fields = ["title", "authors"]
    columns = [
        (_("Titre"), "title"),
        (_("Type"), "get_pub_type_display"),
        (_("Année"), "year"),
        (_("Département"), "department"),
    ]


class PublicationCreate(BaseCreateView):
    model = Publication
    form_class = mf.PublicationForm
    mng_active = "publications"
    page_title = _("Nouvelle publication")
    object_label = _("Publication")
    success_url = reverse_lazy("manage:publication_list")
    cancel_url = "manage:publication_list"

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)


class PublicationUpdate(BaseUpdateView):
    model = Publication
    form_class = mf.PublicationForm
    mng_active = "publications"
    page_title = _("Modifier la publication")
    object_label = _("Publication")
    success_url = reverse_lazy("manage:publication_list")
    cancel_url = "manage:publication_list"


class PublicationDelete(BaseDeleteView):
    model = Publication
    mng_active = "publications"
    page_title = _("Supprimer la publication")
    object_label = _("Publication")
    success_url = reverse_lazy("manage:publication_list")


# ============================================================
#  PROJETS
# ============================================================
class ProjectList(BaseListView):
    model = Project
    mng_active = "projects"
    page_title = _("Projets")
    object_label = _("Projet")
    object_label_plural = _("Projets")
    icon = "bi-geo-alt"
    create_url = "manage:project_create"
    edit_url = "manage:project_edit"
    delete_url = "manage:project_delete"
    search_fields = ["title", "location_description"]
    columns = [
        (_("Titre"), "title"),
        (_("Statut"), "get_status_display"),
        (_("Département"), "department"),
        (_("À la une"), "is_featured"),
    ]


class ProjectCreate(BaseCreateView):
    model = Project
    form_class = mf.ProjectForm
    mng_active = "projects"
    page_title = _("Nouveau projet")
    object_label = _("Projet")
    success_url = reverse_lazy("manage:project_list")
    cancel_url = "manage:project_list"


class ProjectUpdate(BaseUpdateView):
    model = Project
    form_class = mf.ProjectForm
    mng_active = "projects"
    page_title = _("Modifier le projet")
    object_label = _("Projet")
    success_url = reverse_lazy("manage:project_list")
    cancel_url = "manage:project_list"


class ProjectDelete(BaseDeleteView):
    model = Project
    mng_active = "projects"
    page_title = _("Supprimer le projet")
    object_label = _("Projet")
    success_url = reverse_lazy("manage:project_list")


# ============================================================
#  EVENEMENTS
# ============================================================
class EventList(BaseListView):
    model = Event
    mng_active = "events"
    page_title = _("Événements")
    object_label = _("Événement")
    object_label_plural = _("Événements")
    icon = "bi-calendar-event"
    create_url = "manage:event_create"
    edit_url = "manage:event_edit"
    delete_url = "manage:event_delete"
    search_fields = ["title", "location"]
    columns = [
        (_("Titre"), "title"),
        (_("Type"), "get_event_type_display"),
        (_("Début"), "start_at"),
        (_("Publié"), "is_published"),
    ]


class EventCreate(BaseCreateView):
    model = Event
    form_class = mf.EventForm
    mng_active = "events"
    page_title = _("Nouvel événement")
    object_label = _("Événement")
    success_url = reverse_lazy("manage:event_list")
    cancel_url = "manage:event_list"


class EventUpdate(BaseUpdateView):
    model = Event
    form_class = mf.EventForm
    mng_active = "events"
    page_title = _("Modifier l'événement")
    object_label = _("Événement")
    success_url = reverse_lazy("manage:event_list")
    cancel_url = "manage:event_list"


class EventDelete(BaseDeleteView):
    model = Event
    mng_active = "events"
    page_title = _("Supprimer l'événement")
    object_label = _("Événement")
    success_url = reverse_lazy("manage:event_list")


# ============================================================
#  BIBLIOTHEQUE (Documents)
# ============================================================
class DocumentList(BaseListView):
    model = Document
    mng_active = "documents"
    page_title = _("Bibliothèque")
    object_label = _("Document")
    object_label_plural = _("Documents")
    icon = "bi-collection"
    create_url = "manage:document_create"
    edit_url = "manage:document_edit"
    delete_url = "manage:document_delete"
    search_fields = ["title", "author"]
    columns = [
        (_("Titre"), "title"),
        (_("Type"), "get_doc_type_display"),
        (_("Catégorie"), "get_category_display"),
        (_("Téléchargements"), "download_count"),
    ]


class DocumentCreate(BaseCreateView):
    model = Document
    form_class = mf.DocumentForm
    mng_active = "documents"
    page_title = _("Nouveau document")
    object_label = _("Document")
    success_url = reverse_lazy("manage:document_list")
    cancel_url = "manage:document_list"


class DocumentUpdate(BaseUpdateView):
    model = Document
    form_class = mf.DocumentForm
    mng_active = "documents"
    page_title = _("Modifier le document")
    object_label = _("Document")
    success_url = reverse_lazy("manage:document_list")
    cancel_url = "manage:document_list"


class DocumentDelete(BaseDeleteView):
    model = Document
    mng_active = "documents"
    page_title = _("Supprimer le document")
    object_label = _("Document")
    success_url = reverse_lazy("manage:document_list")


# ============================================================
#  PARTENAIRES
# ============================================================
class PartnerList(BaseListView):
    model = Partner
    mng_active = "partners"
    page_title = _("Partenaires")
    object_label = _("Partenaire")
    object_label_plural = _("Partenaires")
    icon = "bi-people"
    create_url = "manage:partner_create"
    edit_url = "manage:partner_edit"
    delete_url = "manage:partner_delete"
    search_fields = ["name", "country"]
    columns = [
        (_("Nom"), "name"),
        (_("Catégorie"), "get_category_display"),
        (_("Pays"), "country"),
        (_("Actif"), "is_active"),
    ]


class PartnerCreate(BaseCreateView):
    model = Partner
    form_class = mf.PartnerForm
    mng_active = "partners"
    page_title = _("Nouveau partenaire")
    object_label = _("Partenaire")
    success_url = reverse_lazy("manage:partner_list")
    cancel_url = "manage:partner_list"


class PartnerUpdate(BaseUpdateView):
    model = Partner
    form_class = mf.PartnerForm
    mng_active = "partners"
    page_title = _("Modifier le partenaire")
    object_label = _("Partenaire")
    success_url = reverse_lazy("manage:partner_list")
    cancel_url = "manage:partner_list"


class PartnerDelete(BaseDeleteView):
    model = Partner
    mng_active = "partners"
    page_title = _("Supprimer le partenaire")
    object_label = _("Partenaire")
    success_url = reverse_lazy("manage:partner_list")


# ============================================================
#  DEPARTEMENTS
# ============================================================
class DepartmentList(BaseListView):
    model = Department
    mng_active = "departments"
    page_title = _("Départements")
    object_label = _("Département")
    object_label_plural = _("Départements")
    icon = "bi-diagram-3"
    create_url = "manage:department_create"
    edit_url = "manage:department_edit"
    delete_url = "manage:department_delete"
    search_fields = ["code", "name", "domain"]
    columns = [
        (_("Sigle"), "code"),
        (_("Nom"), "name"),
        (_("Domaine"), "domain"),
        (_("Actif"), "is_active"),
    ]


class DepartmentCreate(BaseCreateView):
    model = Department
    form_class = mf.DepartmentForm
    mng_active = "departments"
    page_title = _("Nouveau département")
    object_label = _("Département")
    success_url = reverse_lazy("manage:department_list")
    cancel_url = "manage:department_list"


class DepartmentUpdate(BaseUpdateView):
    model = Department
    form_class = mf.DepartmentForm
    mng_active = "departments"
    page_title = _("Modifier le département")
    object_label = _("Département")
    success_url = reverse_lazy("manage:department_list")
    cancel_url = "manage:department_list"


class DepartmentDelete(BaseDeleteView):
    model = Department
    mng_active = "departments"
    page_title = _("Supprimer le département")
    object_label = _("Département")
    success_url = reverse_lazy("manage:department_list")


# ============================================================
#  LABORATOIRES
# ============================================================
class LaboratoryList(BaseListView):
    model = Laboratory
    mng_active = "laboratories"
    page_title = _("Laboratoires")
    object_label = _("Laboratoire")
    object_label_plural = _("Laboratoires")
    icon = "bi-flask"
    create_url = "manage:laboratory_create"
    edit_url = "manage:laboratory_edit"
    delete_url = "manage:laboratory_delete"
    search_fields = ["code", "name"]
    columns = [
        (_("Sigle"), "code"),
        (_("Nom"), "name"),
        (_("Département"), "department"),
        (_("Actif"), "is_active"),
    ]


class LaboratoryCreate(BaseCreateView):
    model = Laboratory
    form_class = mf.LaboratoryForm
    mng_active = "laboratories"
    page_title = _("Nouveau laboratoire")
    object_label = _("Laboratoire")
    success_url = reverse_lazy("manage:laboratory_list")
    cancel_url = "manage:laboratory_list"


class LaboratoryUpdate(BaseUpdateView):
    model = Laboratory
    form_class = mf.LaboratoryForm
    mng_active = "laboratories"
    page_title = _("Modifier le laboratoire")
    object_label = _("Laboratoire")
    success_url = reverse_lazy("manage:laboratory_list")
    cancel_url = "manage:laboratory_list"


class LaboratoryDelete(BaseDeleteView):
    model = Laboratory
    mng_active = "laboratories"
    page_title = _("Supprimer le laboratoire")
    object_label = _("Laboratoire")
    success_url = reverse_lazy("manage:laboratory_list")


# ============================================================
#  SERVICES
# ============================================================
class ServiceList(BaseListView):
    model = Service
    mng_active = "services"
    page_title = _("Services")
    object_label = _("Service")
    object_label_plural = _("Services")
    icon = "bi-briefcase"
    create_url = "manage:service_create"
    edit_url = "manage:service_edit"
    delete_url = "manage:service_delete"
    search_fields = ["code", "name"]
    columns = [
        (_("Sigle"), "code"),
        (_("Nom"), "name"),
        (_("Département"), "department"),
        (_("Laboratoire"), "laboratory"),
        (_("Actif"), "is_active"),
    ]


class ServiceCreate(BaseCreateView):
    model = Service
    form_class = mf.ServiceForm
    mng_active = "services"
    page_title = _("Nouveau service")
    object_label = _("Service")
    success_url = reverse_lazy("manage:service_list")
    cancel_url = "manage:service_list"


class ServiceUpdate(BaseUpdateView):
    model = Service
    form_class = mf.ServiceForm
    mng_active = "services"
    page_title = _("Modifier le service")
    object_label = _("Service")
    success_url = reverse_lazy("manage:service_list")
    cancel_url = "manage:service_list"


class ServiceDelete(BaseDeleteView):
    model = Service
    mng_active = "services"
    page_title = _("Supprimer le service")
    object_label = _("Service")
    success_url = reverse_lazy("manage:service_list")


# ============================================================
#  GOUVERNANCE
# ============================================================
class GovernanceList(BaseListView):
    model = GovernanceMember
    mng_active = "governance"
    page_title = _("Gouvernance")
    object_label = _("Membre")
    object_label_plural = _("Membres de la gouvernance")
    icon = "bi-person-badge"
    create_url = "manage:governance_create"
    edit_url = "manage:governance_edit"
    delete_url = "manage:governance_delete"
    search_fields = ["full_name", "role"]
    columns = [
        (_("Nom"), "full_name"),
        (_("Fonction"), "role"),
        (_("Instance"), "get_body_display"),
        (_("Actif"), "is_active"),
    ]


class GovernanceCreate(BaseCreateView):
    model = GovernanceMember
    form_class = mf.GovernanceMemberForm
    mng_active = "governance"
    page_title = _("Nouveau membre")
    object_label = _("Membre")
    success_url = reverse_lazy("manage:governance_list")
    cancel_url = "manage:governance_list"


class GovernanceUpdate(BaseUpdateView):
    model = GovernanceMember
    form_class = mf.GovernanceMemberForm
    mng_active = "governance"
    page_title = _("Modifier le membre")
    object_label = _("Membre")
    success_url = reverse_lazy("manage:governance_list")
    cancel_url = "manage:governance_list"


class GovernanceDelete(BaseDeleteView):
    model = GovernanceMember
    mng_active = "governance"
    page_title = _("Supprimer le membre")
    object_label = _("Membre")
    success_url = reverse_lazy("manage:governance_list")


# ============================================================
#  HISTORIQUE
# ============================================================
class HistoryList(BaseListView):
    model = HistoryEntry
    mng_active = "history"
    page_title = _("Historique")
    object_label = _("Étape")
    object_label_plural = _("Étapes historiques")
    icon = "bi-clock-history"
    create_url = "manage:history_create"
    edit_url = "manage:history_edit"
    delete_url = "manage:history_delete"
    search_fields = ["title"]
    columns = [
        (_("Année"), "year"),
        (_("Titre"), "title"),
    ]


class HistoryCreate(BaseCreateView):
    model = HistoryEntry
    form_class = mf.HistoryEntryForm
    mng_active = "history"
    page_title = _("Nouvelle étape")
    object_label = _("Étape")
    success_url = reverse_lazy("manage:history_list")
    cancel_url = "manage:history_list"


class HistoryUpdate(BaseUpdateView):
    model = HistoryEntry
    form_class = mf.HistoryEntryForm
    mng_active = "history"
    page_title = _("Modifier l'étape")
    object_label = _("Étape")
    success_url = reverse_lazy("manage:history_list")
    cancel_url = "manage:history_list"


class HistoryDelete(BaseDeleteView):
    model = HistoryEntry
    mng_active = "history"
    page_title = _("Supprimer l'étape")
    object_label = _("Étape")
    success_url = reverse_lazy("manage:history_list")


# ============================================================
#  DECRETS
# ============================================================
class DecretList(BaseListView):
    model = Decret
    mng_active = "decrets"
    page_title = _("Décrets")
    object_label = _("Décret")
    object_label_plural = _("Décrets")
    icon = "bi-file-earmark-ruled"
    create_url = "manage:decret_create"
    edit_url = "manage:decret_edit"
    delete_url = "manage:decret_delete"
    search_fields = ["reference", "title"]
    columns = [
        (_("Référence"), "reference"),
        (_("Titre"), "title"),
        (_("Signé le"), "date_signature"),
    ]


class DecretCreate(BaseCreateView):
    model = Decret
    form_class = mf.DecretForm
    mng_active = "decrets"
    page_title = _("Nouveau décret")
    object_label = _("Décret")
    success_url = reverse_lazy("manage:decret_list")
    cancel_url = "manage:decret_list"


class DecretUpdate(BaseUpdateView):
    model = Decret
    form_class = mf.DecretForm
    mng_active = "decrets"
    page_title = _("Modifier le décret")
    object_label = _("Décret")
    success_url = reverse_lazy("manage:decret_list")
    cancel_url = "manage:decret_list"


class DecretDelete(BaseDeleteView):
    model = Decret
    mng_active = "decrets"
    page_title = _("Supprimer le décret")
    object_label = _("Décret")
    success_url = reverse_lazy("manage:decret_list")


# ============================================================
#  DOCUMENTS INSTITUTIONNELS
# ============================================================
class InstitutionalDocumentList(BaseListView):
    model = InstitutionalDocument
    mng_active = "inst_docs"
    page_title = _("Documents institutionnels")
    object_label = _("Document")
    object_label_plural = _("Documents institutionnels")
    icon = "bi-folder"
    create_url = "manage:institutional_document_create"
    edit_url = "manage:institutional_document_edit"
    delete_url = "manage:institutional_document_delete"
    search_fields = ["title"]
    columns = [
        (_("Titre"), "title"),
        (_("Type"), "get_doc_type_display"),
        (_("Année"), "year"),
    ]


class InstitutionalDocumentCreate(BaseCreateView):
    model = InstitutionalDocument
    form_class = mf.InstitutionalDocumentForm
    mng_active = "inst_docs"
    page_title = _("Nouveau document")
    object_label = _("Document")
    success_url = reverse_lazy("manage:institutional_document_list")
    cancel_url = "manage:institutional_document_list"


class InstitutionalDocumentUpdate(BaseUpdateView):
    model = InstitutionalDocument
    form_class = mf.InstitutionalDocumentForm
    mng_active = "inst_docs"
    page_title = _("Modifier le document")
    object_label = _("Document")
    success_url = reverse_lazy("manage:institutional_document_list")
    cancel_url = "manage:institutional_document_list"


class InstitutionalDocumentDelete(BaseDeleteView):
    model = InstitutionalDocument
    mng_active = "inst_docs"
    page_title = _("Supprimer le document")
    object_label = _("Document")
    success_url = reverse_lazy("manage:institutional_document_list")


# ============================================================
#  UTILISATEURS (admin+ uniquement)
# ============================================================
class AdminPlusRequiredMixin(StaffRequiredMixin):
    def test_func(self):
        u = self.request.user
        return u.is_authenticated and u.is_staff and getattr(u, "is_admin_plus", False)


class UserList(AdminPlusRequiredMixin, ManageContextMixin, ListView):
    model = User
    template_name = "manage/list.html"
    context_object_name = "objects"
    paginate_by = 20
    mng_active = "users"
    page_title = _("Utilisateurs")

    columns = [
        (_("Email"), "email"),
        (_("Nom"), "get_full_name"),
        (_("Rôle"), "get_role_display"),
        (_("Actif"), "is_active"),
    ]
    create_url = "manage:user_create"
    edit_url = "manage:user_edit"
    delete_url = "manage:user_delete"
    object_label = _("Utilisateur")
    object_label_plural = _("Utilisateurs")
    search_fields = ["email", "first_name", "last_name"]
    icon = "bi-person-gear"

    def get_queryset(self):
        qs = super().get_queryset()
        q = self.request.GET.get("q", "").strip()
        if q:
            from django.db.models import Q
            qs = qs.filter(
                Q(email__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q)
            )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            "columns": self.columns,
            "create_url": self.create_url,
            "edit_url": self.edit_url,
            "delete_url": self.delete_url,
            "object_label": self.object_label,
            "object_label_plural": self.object_label_plural,
            "search_query": self.request.GET.get("q", ""),
            "has_search": True,
            "list_icon": self.icon,
        })
        return ctx


class UserCreate(AdminPlusRequiredMixin, ManageContextMixin, CreateView):
    model = User
    form_class = mf.UserForm
    template_name = "manage/form.html"
    mng_active = "users"
    page_title = _("Nouvel utilisateur")
    object_label = _("Utilisateur")
    success_url = reverse_lazy("manage:user_list")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["is_create"] = True
        ctx["object_label"] = self.object_label
        ctx["cancel_url"] = "manage:user_list"
        return ctx

    def form_valid(self, form):
        user = form.save(commit=False)
        user.set_password(User.objects.make_random_password() if hasattr(User.objects, "make_random_password") else "Ireg@2025")
        user.save()
        messages.success(self.request, _("Utilisateur créé. Mot de passe temporaire : Ireg@2025 (à changer)."))
        return super().form_valid(form)


class UserUpdate(AdminPlusRequiredMixin, ManageContextMixin, UpdateView):
    model = User
    form_class = mf.UserForm
    template_name = "manage/form.html"
    mng_active = "users"
    page_title = _("Modifier l'utilisateur")
    object_label = _("Utilisateur")
    success_url = reverse_lazy("manage:user_list")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["is_create"] = False
        ctx["object_label"] = self.object_label
        ctx["cancel_url"] = "manage:user_list"
        return ctx

    def form_valid(self, form):
        messages.success(self.request, _("Utilisateur mis à jour."))
        return super().form_valid(form)


class UserDelete(AdminPlusRequiredMixin, ManageContextMixin, DeleteView):
    model = User
    template_name = "manage/confirm_delete.html"
    mng_active = "users"
    page_title = _("Supprimer l'utilisateur")
    object_label = _("Utilisateur")
    success_url = reverse_lazy("manage:user_list")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["object_label"] = self.object_label
        return ctx

    def form_valid(self, form):
        messages.success(self.request, _("Utilisateur supprimé."))
        return super().form_valid(form)


# ============================================================
#  MESSAGES DE CONTACT
# ============================================================
class ContactList(BaseListView):
    model = ContactRequest
    mng_active = "contacts"
    page_title = _("Messages de contact")
    object_label = _("Message")
    object_label_plural = _("Messages")
    icon = "bi-envelope"
    edit_url = "manage:contact_detail"
    delete_url = "manage:contact_delete"
    search_fields = ["full_name", "email", "organisation"]
    columns = [
        (_("Expéditeur"), "full_name"),
        (_("Type"), "get_request_type_display"),
        (_("Reçu le"), "created_at"),
        (_("Statut"), "is_read"),
    ]

    def get_queryset(self):
        qs = super().get_queryset()
        f = self.request.GET.get("filter")
        if f == "unread":
            qs = qs.filter(is_read=False, is_archived=False)
        elif f == "archived":
            qs = qs.filter(is_archived=True)
        else:
            qs = qs.filter(is_archived=False)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["current_filter"] = self.request.GET.get("filter", "")
        return ctx


class ContactDetail(StaffRequiredMixin, ManageContextMixin, DetailView):
    model = ContactRequest
    template_name = "manage/contact_detail.html"
    context_object_name = "message"
    mng_active = "contacts"
    page_title = _("Message de contact")

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        if not obj.is_read:
            obj.is_read = True
            obj.save(update_fields=["is_read"])
        return obj


class ContactDelete(BaseDeleteView):
    model = ContactRequest
    mng_active = "contacts"
    page_title = _("Supprimer le message")
    object_label = _("Message")
    success_url = reverse_lazy("manage:contact_list")


def contact_toggle_archive(request, pk):
    """Archive / desarchive un message de contact."""
    if not (request.user.is_authenticated and request.user.is_staff):
        return render(request, "manage/forbidden.html", status=403)
    msg = get_object_or_404(ContactRequest, pk=pk)
    msg.is_archived = not msg.is_archived
    msg.save(update_fields=["is_archived"])
    if msg.is_archived:
        messages.success(request, _("Message archivé."))
    else:
        messages.success(request, _("Message désarchivé."))
    return redirect("manage:contact_list")


# ============================================================
#  LOGIN BACK-OFFICE
# ============================================================
from apps.core.models import PublicationStatus  # noqa: E402


def manage_login(request):
    """Page de login personnalisée pour le back-office."""
    if request.user.is_authenticated:
        return redirect("manage:dashboard")
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")
        user = authenticate(request, username=email, password=password)
        if user and user.is_staff:
            login(request, user)
            return redirect("manage:dashboard")
        else:
            return render(request, "manage/login.html", {
                "form": {"non_field_errors": [_("Email ou mot de passe incorrect, ou compte non autorisé.")]}
            })
    return render(request, "manage/login.html", {"form": {}})


def manage_logout(request):
    """Déconnexion du back-office."""
    logout(request)
    return redirect("manage:login")


def dashboard(request):
    """Tableau de bord global du back-office."""
    if not request.user.is_authenticated:
        return render(request, "manage/forbidden.html", status=403)
    if not request.user.is_staff:
        return render(request, "manage/forbidden.html", status=403)

    stats = {
        "articles": Article.objects.count(),
        "articles_draft": Article.objects.filter(status=PublicationStatus.DRAFT).count(),
        "publications": Publication.objects.count(),
        "projects": Project.objects.count(),
        "events": Event.objects.count(),
        "documents": Document.objects.count(),
        "partners": Partner.objects.count(),
        "departments": Department.objects.count(),
        "laboratories": Laboratory.objects.count(),
        "services": Service.objects.count(),
        "contact_unread": ContactRequest.objects.filter(is_read=False, is_archived=False).count(),
    }

    recent_articles = Article.objects.select_related("author").order_by("-created_at")[:5]
    recent_contacts = ContactRequest.objects.filter(is_archived=False).order_by("-created_at")[:5]
    recent_publications = Publication.objects.order_by("-created_at")[:5]

    context = {
        "mng_active": "dashboard",
        "page_title": _("Tableau de bord"),
        "mng_unread_count": stats["contact_unread"],
        "stats": stats,
        "recent_articles": recent_articles,
        "recent_contacts": recent_contacts,
        "recent_publications": recent_publications,
    }
    return render(request, "manage/dashboard.html", context)
