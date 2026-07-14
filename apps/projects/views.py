import json

from django.shortcuts import render, get_object_or_404
from .models import Project

def index(request):
    projects = Project.objects.select_related('department').order_by('order')

    status = request.GET.get('status')
    department = request.GET.get('department')
    if status:
        projects = projects.filter(status=status)
    if department:
        projects = projects.filter(department_id=department)

    markers = [
        {
            'title': p.title,
            'lat': float(p.latitude),
            'lng': float(p.longitude),
            'status': p.get_status_display(),
            'url': p.get_absolute_url(),
            'location': p.location_description or 'Guinee',
        }
        for p in projects
        if p.latitude is not None and p.longitude is not None
    ]

    return render(request, 'projects/index.html', {
        'projects': projects,
        'markers_json': json.dumps(markers),
    })

def detail(request, slug):
    project = get_object_or_404(Project, slug=slug)
    return render(request, 'projects/detail.html', {'project': project})