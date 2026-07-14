from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _

from apps.news.models import Article
from apps.contact.models import ContactRequest
from .forms import ArticleForm


@login_required
def dashboard(request):
    """Dashboard back-office IREG (/fr/manage/)."""
    # Statistiques rapides
    stats = {
        "articles_draft": Article.objects.filter(status="draft").count(),
        "articles_revision": Article.objects.filter(status="review").count(),
        "contact_unread": ContactRequest.objects.filter(is_read=False).count(),
    }

    # Contenus recents
    recent_articles = Article.objects.select_related("author").order_by("-created_at")[:5]
    recent_contacts = ContactRequest.objects.order_by("-created_at")[:5]

    context = {
        "stats": stats,
        "recent_articles": recent_articles,
        "recent_contacts": recent_contacts,
    }
    return render(request, "accounts/dashboard.html", context)


@login_required
def article_list(request):
    """Liste des articles pour le back-office (MF07)."""
    articles = Article.objects.select_related("author").order_by("-created_at")
    status = request.GET.get("status")
    if status:
        articles = articles.filter(status=status)
    return render(request, "accounts/article_list.html", {"articles": articles, "current_status": status})


@login_required
def article_create(request):
    """Creation d'un article avec editeur riche TipTap."""
    if request.method == "POST":
        form = ArticleForm(request.POST, request.FILES)
        if form.is_valid():
            article = form.save(commit=False)
            if not article.author_id:
                article.author = request.user
            article.save()
            messages.success(request, _("Article cree avec succes."))
            return redirect("manage:article_list")
    else:
        form = ArticleForm()
    return render(request, "accounts/article_form.html", {"form": form, "is_create": True})


@login_required
def article_edit(request, pk):
    """Edition d'un article existant."""
    article = get_object_or_404(Article, pk=pk)
    if request.method == "POST":
        form = ArticleForm(request.POST, request.FILES, instance=article)
        if form.is_valid():
            form.save()
            messages.success(request, _("Article mis a jour."))
            return redirect("manage:article_list")
    else:
        form = ArticleForm(instance=article)
    return render(
        request,
        "accounts/article_form.html",
        {"form": form, "is_create": False, "article": article},
    )
