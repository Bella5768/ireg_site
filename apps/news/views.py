from django.shortcuts import render, get_object_or_404
from .models import Article

def index(request):
    articles = Article.objects.filter(status='published').select_related('author').order_by('-published_at')
    return render(request, 'news/index.html', {'articles': articles})

def detail(request, slug):
    article = get_object_or_404(Article, slug=slug, status='published')
    return render(request, 'news/detail.html', {'article': article})