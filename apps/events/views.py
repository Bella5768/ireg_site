from django.shortcuts import render, get_object_or_404
from .models import Event

def index(request):
    events = Event.objects.filter(is_published=True).order_by('start_at')
    return render(request, 'events/index.html', {'events': events})

def detail(request, slug):
    event = get_object_or_404(Event, slug=slug, is_published=True)
    return render(request, 'events/detail.html', {'event': event})