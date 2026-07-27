from django.urls import path

from . import views

app_name = "departments"

urlpatterns = [
    path("", views.index, name="index"),
    path("laboratoires/<slug:slug>/", views.laboratory_detail, name="laboratory_detail"),
    path("services/", views.service_list, name="service_list"),
    path("services/<slug:slug>/", views.service_detail, name="service_detail"),
    path("<slug:slug>/", views.detail, name="detail"),
]
