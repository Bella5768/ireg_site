from django.shortcuts import render, get_object_or_404
from .models import Partner

def index(request):
    partners = Partner.objects.filter(is_active=True).order_by('order')
    return render(request, 'partners/index.html', {'partners': partners})

def detail(request, slug):
    partner = get_object_or_404(Partner, slug=slug, is_active=True)
    return render(request, 'partners/detail.html', {'partner': partner})