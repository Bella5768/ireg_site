from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _

from apps.news.models import Article
from apps.contact.models import ContactRequest
from .forms import ArticleForm


def _unread_count():
    return ContactRequest.objects.filter(is_read=False, is_archived=False).count()


@login_required
def article_list(request):
    """Liste des articles pour le back-office (MF07)."""
    articles = Article.objects.select_related("author").order_by("-created_at")
    status = request.GET.get("status")
    if status:
        articles = articles.filter(status=status)
    q = request.GET.get("q", "").strip()
    if q:
        articles = articles.filter(title__icontains=q)
    return render(request, "accounts/article_list.html", {
        "articles": articles,
        "current_status": status,
        "search_query": q,
        "mng_active": "articles",
        "page_title": _("Actualités"),
        "mng_unread_count": _unread_count(),
    })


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
            messages.success(request, _("Article créé avec succès."))
            return redirect("manage:article_list")
    else:
        form = ArticleForm()
    return render(request, "accounts/article_form.html", {
        "form": form, "is_create": True,
        "mng_active": "articles",
        "page_title": _("Nouvel article"),
        "mng_unread_count": _unread_count(),
    })


@login_required
def article_edit(request, pk):
    """Edition d'un article existant."""
    article = get_object_or_404(Article, pk=pk)
    if request.method == "POST":
        form = ArticleForm(request.POST, request.FILES, instance=article)
        if form.is_valid():
            form.save()
            messages.success(request, _("Article mis à jour."))
            return redirect("manage:article_list")
    else:
        form = ArticleForm(instance=article)
    return render(
        request,
        "accounts/article_form.html",
        {
            "form": form, "is_create": False, "article": article,
            "mng_active": "articles",
            "page_title": _("Modifier l'article"),
            "mng_unread_count": _unread_count(),
        },
    )


@login_required
def article_delete(request, pk):
    """Suppression d'un article."""
    article = get_object_or_404(Article, pk=pk)
    if request.method == "POST":
        article.delete()
        messages.success(request, _("Article supprimé."))
        return redirect("manage:article_list")
    return render(request, "manage/confirm_delete.html", {
        "object": article,
        "object_label": _("Article"),
        "mng_active": "articles",
        "page_title": _("Supprimer l'article"),
        "mng_unread_count": _unread_count(),
    })
