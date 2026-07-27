"""Vues generales : accueil et pages d'erreur."""
from django.shortcuts import render

from apps.departments.models import Department
from apps.news.models import Article
from apps.partners.models import Partner
from apps.projects.models import Project
from apps.publications.models import Publication


def home(request):
    """Page d'accueil publique (MF01)."""
    # Chiffres cles (statiques pour l'instant - pourront etre dynamiques)
    stats = {
        "cadres": 109,
        "departements": Department.objects.filter(is_active=True).count(),
        "articles_2025": Publication.objects.filter(year=2025).count(),
        "partenariats": Partner.objects.filter(is_active=True).count(),
    }

    # Actualites recentes (3 dernieres publiees)
    recent_news = Article.objects.filter(
        status="published"
    ).select_related("author").order_by("-published_at")[:3]

    # Projets en cours (3 projets actifs, mis en avant en priorite)
    featured_projects = Project.objects.filter(
        status="en_cours"
    ).select_related("department").order_by("-is_featured", "order")[:3]

    # Publications recentes (3 dernieres)
    recent_publications = Publication.objects.filter(
        status="published"
    ).select_related("department").order_by("-year", "-created_at")[:3]

    # Partenaires (frise)
    partners = Partner.objects.filter(is_active=True).order_by("order")[:5]

    # Evenements a venir (3 prochains)
    from apps.events.models import Event
    from django.utils import timezone
    upcoming_events = Event.objects.filter(
        is_published=True, start_at__gte=timezone.now()
    ).order_by("start_at")[:3]

    context = {
        "stats": stats,
        "recent_news": recent_news,
        "featured_projects": featured_projects,
        "recent_publications": recent_publications,
        "partners": partners,
        "upcoming_events": upcoming_events,
    }
    return render(request, "core/home.html", context)


def custom_404(request, exception=None):
    return render(request, "core/404.html", status=404)


def custom_500(request):
    return render(request, "core/500.html", status=500)
