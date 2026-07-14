from django.shortcuts import render, get_object_or_404
from .models import Publication

def index(request):
    """Liste des publications avec filtres (MF05)."""
    publications = Publication.objects.filter(status="published").select_related("department")

    # Filtres
    pub_type = request.GET.get("pub_type")
    year = request.GET.get("year")

    if pub_type:
        publications = publications.filter(pub_type=pub_type)
    if year:
        publications = publications.filter(year=year)

    publications = publications.order_by("-year", "-created_at")

    return render(request, "publications/index.html", {"publications": publications})

def detail(request, slug):
    pub = get_object_or_404(Publication, slug=slug, status="published")
    return render(request, "publications/detail.html", {"publication": pub})