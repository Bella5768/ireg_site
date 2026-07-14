from django.shortcuts import render

from .models import Decret, GovernanceMember, HistoryEntry, InstitutionalDocument


def index(request):
    """Page À propos (MF02) : historique, gouvernance, decrets, documents."""
    # Historique (frise)
    history = HistoryEntry.objects.all().order_by("year")

    # Gouvernance (Direction Generale)
    direction = GovernanceMember.objects.filter(body="direction", is_active=True).order_by("order")
    ca = GovernanceMember.objects.filter(body="ca", is_active=True).order_by("order")
    cs = GovernanceMember.objects.filter(body="cs", is_active=True).order_by("order")
    appui = GovernanceMember.objects.filter(body="appui", is_active=True).order_by("order")

    # Decrets
    decrets = Decret.objects.all().order_by("order", "-date_signature")

    # Documents institutionnels
    documents = InstitutionalDocument.objects.filter(year__isnull=False).order_by("-year", "order")

    context = {
        "history": history,
        "direction": direction,
        "ca": ca,
        "cs": cs,
        "appui": appui,
        "decrets": decrets,
        "documents": documents,
    }
    return render(request, "institution/index.html", context)
