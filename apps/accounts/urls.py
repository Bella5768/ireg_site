"""URLs du back-office IREG (Phase 5)."""
from django.urls import path

from . import views

app_name = "manage"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("articles/", views.article_list, name="article_list"),
    path("articles/nouveau/", views.article_create, name="article_create"),
    path("articles/<int:pk>/modifier/", views.article_edit, name="article_edit"),
]
