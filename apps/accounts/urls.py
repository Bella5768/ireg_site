"""URLs du back-office complet IREG (packoffice)."""
from django.urls import include, path

from . import views
from . import manage_views as mv

app_name = "manage"


def _crud(prefix, name, list_v, create_v, edit_v, delete_v):
    """Genere les 4 routes CRUD standard pour un type de contenu."""
    return [
        path(f"{prefix}/", list_v.as_view(), name=f"{name}_list"),
        path(f"{prefix}/nouveau/", create_v.as_view(), name=f"{name}_create"),
        path(f"{prefix}/<int:pk>/modifier/", edit_v.as_view(), name=f"{name}_edit"),
        path(f"{prefix}/<int:pk>/supprimer/", delete_v.as_view(), name=f"{name}_delete"),
    ]


urlpatterns = [
    path("login/", mv.manage_login, name="login"),
    path("logout/", mv.manage_logout, name="logout"),
    path("", mv.dashboard, name="dashboard"),

    # Actualites (vues fonctionnelles existantes)
    path("articles/", views.article_list, name="article_list"),
    path("articles/nouveau/", views.article_create, name="article_create"),
    path("articles/<int:pk>/modifier/", views.article_edit, name="article_edit"),
    path("articles/<int:pk>/supprimer/", views.article_delete, name="article_delete"),
]

# CRUD generiques
urlpatterns += _crud("publications", "publication", mv.PublicationList, mv.PublicationCreate, mv.PublicationUpdate, mv.PublicationDelete)
urlpatterns += _crud("projets", "project", mv.ProjectList, mv.ProjectCreate, mv.ProjectUpdate, mv.ProjectDelete)
urlpatterns += _crud("evenements", "event", mv.EventList, mv.EventCreate, mv.EventUpdate, mv.EventDelete)
urlpatterns += _crud("bibliotheque", "document", mv.DocumentList, mv.DocumentCreate, mv.DocumentUpdate, mv.DocumentDelete)
urlpatterns += _crud("partenaires", "partner", mv.PartnerList, mv.PartnerCreate, mv.PartnerUpdate, mv.PartnerDelete)
urlpatterns += _crud("departements", "department", mv.DepartmentList, mv.DepartmentCreate, mv.DepartmentUpdate, mv.DepartmentDelete)
urlpatterns += _crud("laboratoires", "laboratory", mv.LaboratoryList, mv.LaboratoryCreate, mv.LaboratoryUpdate, mv.LaboratoryDelete)
urlpatterns += _crud("services", "service", mv.ServiceList, mv.ServiceCreate, mv.ServiceUpdate, mv.ServiceDelete)
urlpatterns += _crud("gouvernance", "governance", mv.GovernanceList, mv.GovernanceCreate, mv.GovernanceUpdate, mv.GovernanceDelete)
urlpatterns += _crud("historique", "history", mv.HistoryList, mv.HistoryCreate, mv.HistoryUpdate, mv.HistoryDelete)
urlpatterns += _crud("decrets", "decret", mv.DecretList, mv.DecretCreate, mv.DecretUpdate, mv.DecretDelete)
urlpatterns += _crud("documents-institutionnels", "institutional_document", mv.InstitutionalDocumentList, mv.InstitutionalDocumentCreate, mv.InstitutionalDocumentUpdate, mv.InstitutionalDocumentDelete)
urlpatterns += _crud("utilisateurs", "user", mv.UserList, mv.UserCreate, mv.UserUpdate, mv.UserDelete)

# Messages de contact (pas de creation)
urlpatterns += [
    path("messages/", mv.ContactList.as_view(), name="contact_list"),
    path("messages/<int:pk>/", mv.ContactDetail.as_view(), name="contact_detail"),
    path("messages/<int:pk>/archiver/", mv.contact_toggle_archive, name="contact_toggle_archive"),
    path("messages/<int:pk>/supprimer/", mv.ContactDelete.as_view(), name="contact_delete"),
]
