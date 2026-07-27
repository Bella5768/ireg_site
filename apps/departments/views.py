from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404

from .models import Department, Laboratory, Service


def index(request):
    """Liste des departements (MF03)."""
    departments = Department.objects.filter(is_active=True).prefetch_related("laboratories")
    return render(request, "departments/index.html", {"departments": departments})


def detail(request, slug):
    """Page detail d'un departement (MF03)."""
    dept = get_object_or_404(Department, slug=slug, is_active=True)
    return render(request, "departments/detail.html", {"department": dept})


def laboratory_detail(request, slug):
    """Page detail d'un laboratoire (MF04)."""
    lab = get_object_or_404(Laboratory, slug=slug, is_active=True)
    return render(request, "departments/laboratory_detail.html", {"laboratory": lab})


def service_list(request):
    """Liste des services."""
    services = Service.objects.filter(is_active=True).select_related("department", "laboratory")
    return render(request, "departments/service_list.html", {"services": services})


def service_detail(request, slug):
    """Page detail d'un service."""
    service = get_object_or_404(Service, slug=slug, is_active=True)
    return render(request, "departments/service_detail.html", {"service": service})
