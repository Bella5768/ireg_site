"""IREG - configuration racine des URLs.

Structure :
  /admin/                 -> admin Django (backup - le vrai back-office est /manage/)
  /manage/                -> back-office personnalise
  /api/v1/                -> API REST + docs Swagger
  /fr/... /en/...         -> front-office bilingue (i18n_patterns)
  /media/, /static/       -> fichiers uploads et assets
"""
from django.conf import settings
from django.conf.urls.i18n import i18n_patterns
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

from apps.core.sitemaps import (
    ArticleSitemap,
    DepartmentSitemap,
    DocumentSitemap,
    EventSitemap,
    LaboratorySitemap,
    PartnerSitemap,
    ProjectSitemap,
    PublicationSitemap,
    StaticSitemap,
)

# --- URLs sans prefixe de langue (API, admin, media) ---
urlpatterns = [
    path("admin/", admin.site.urls),

    # Sitemap SEO
    path(
        "sitemap.xml",
        sitemap,
        {
            "sitemaps": {
                "static": StaticSitemap,
                "departments": DepartmentSitemap,
                "laboratories": LaboratorySitemap,
                "articles": ArticleSitemap,
                "publications": PublicationSitemap,
                "projects": ProjectSitemap,
                "events": EventSitemap,
                "documents": DocumentSitemap,
                "partners": PartnerSitemap,
            }
        },
        name="django.contrib.sitemaps.views.sitemap",
    ),

    # API REST versionnee
    path("api/v1/", include("apps.core.api_urls")),
    path("api/v1/schema/", SpectacularAPIView.as_view(), name="api-schema"),
    path(
        "api/v1/docs/",
        SpectacularSwaggerView.as_view(url_name="api-schema"),
        name="api-docs",
    ),
    path(
        "api/v1/redoc/",
        SpectacularRedocView.as_view(url_name="api-schema"),
        name="api-redoc",
    ),

    # Bascule de langue
    path("i18n/", include("django.conf.urls.i18n")),
]

# --- URLs prefixees par la langue (/fr/... /en/...) ---
urlpatterns += i18n_patterns(
    path("", include("apps.core.urls")),
    path("a-propos/", include("apps.institution.urls")),
    path("departements/", include("apps.departments.urls")),
    path("publications/", include("apps.publications.urls")),
    path("projets/", include("apps.projects.urls")),
    path("actualites/", include("apps.news.urls")),
    path("agenda/", include("apps.events.urls")),
    path("bibliotheque/", include("apps.library.urls")),
    path("partenaires/", include("apps.partners.urls")),
    path("contact/", include("apps.contact.urls")),
    path("manage/", include("apps.accounts.urls")),
    path("manage/medias/", include("apps.media_library.urls")),
    prefix_default_language=True,
)

# --- Media / static en dev ---
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])

    try:
        import debug_toolbar
        urlpatterns = [path("__debug__/", include(debug_toolbar.urls))] + urlpatterns
    except ImportError:
        pass

# --- Handlers d'erreur (a implementer dans apps.core.views) ---
handler404 = "apps.core.views.custom_404"
handler500 = "apps.core.views.custom_500"
