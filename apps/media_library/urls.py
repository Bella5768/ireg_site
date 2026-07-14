from django.urls import path

from . import views

app_name = "manage_media"

urlpatterns = [
    path("", views.index, name="index"),
    path("ajouter/", views.upload, name="upload"),
    path("<int:pk>/supprimer/", views.delete, name="delete"),
]
