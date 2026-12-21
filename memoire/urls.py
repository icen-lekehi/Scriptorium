from django.urls import path
from . import views

app_name = "memoire"

urlpatterns = [
    path("", views.index, name="index"),
    path("etape/<int:etape_id>/valider/", views.valider_etape, name="valider_etape"),
    path("circuit/<slug:slug>/reset/", views.reset_circuit, name="reset_circuit"),
]
