from django.shortcuts import render, get_object_or_404
from .models import Document

def index(request):
    documents = Document.objects.filter(is_public=True).order_by('-created_at')
    return render(request, 'library/index.html', {'documents': documents})

def detail(request, slug):
    doc = get_object_or_404(Document, slug=slug, is_public=True)
    return render(request, 'library/detail.html', {'document': doc})