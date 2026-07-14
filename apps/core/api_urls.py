"""Point d'entree API v1 - agrege les routers des autres apps."""
from django.http import JsonResponse
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenBlacklistView,
)

from apps.departments import api_views as dept_api
from apps.publications import api_views as pub_api
from apps.projects import api_views as proj_api
from apps.news import api_views as news_api
from apps.events import api_views as event_api
from apps.library import api_views as lib_api
from apps.partners import api_views as partner_api

router = DefaultRouter()

# Enregistrement des ViewSets
router.register(r"departments", dept_api.DepartmentViewSet, basename="department")
router.register(r"laboratories", dept_api.LaboratoryViewSet, basename="laboratory")
router.register(r"publications", pub_api.PublicationViewSet, basename="publication")
router.register(r"projects", proj_api.ProjectViewSet, basename="project")
router.register(r"news", news_api.ArticleViewSet, basename="article")
router.register(r"events", event_api.EventViewSet, basename="event")
router.register(r"library", lib_api.DocumentViewSet, basename="document")
router.register(r"partners", partner_api.PartnerViewSet, basename="partner")
router.register(r"conventions", partner_api.ConventionViewSet, basename="convention")


def api_root(request):
    return JsonResponse({
        "name": "IREG API",
        "version": "1.0.0",
        "docs": "/api/v1/docs/",
        "endpoints": {
            "auth_login": "/api/v1/auth/login/",
            "auth_refresh": "/api/v1/auth/refresh/",
            "auth_logout": "/api/v1/auth/logout/",
            "departments": "/api/v1/departments/",
            "laboratories": "/api/v1/laboratories/",
            "publications": "/api/v1/publications/",
            "projects": "/api/v1/projects/",
            "news": "/api/v1/news/",
            "events": "/api/v1/events/",
            "library": "/api/v1/library/",
            "partners": "/api/v1/partners/",
        },
    })


urlpatterns = [
    path("", api_root, name="api-root"),

    # --- Authentification JWT ---
    path("auth/login/", TokenObtainPairView.as_view(), name="jwt-login"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="jwt-refresh"),
    path("auth/logout/", TokenBlacklistView.as_view(), name="jwt-logout"),

    # --- Endpoints metier (ViewSets) ---
    path("", include(router.urls)),
]
