from django.urls import path

from . import views

app_name = "departments"

urlpatterns = [
    path("", views.index, name="index"),
    path("<slug:slug>/", views.detail, name="detail"),
    path("laboratoires/<slug:slug>/", views.laboratory_detail, name="laboratory_detail"),
]
