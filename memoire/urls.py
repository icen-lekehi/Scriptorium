from django.urls import path
from . import views

app_name = "memoire"

urlpatterns = [
    path("", views.index, name="index"),
    path("accueil/", views.accueil, name="accueil"),
    path("jouer/", views.jouer, name="jouer"),
    path("reinitialiser/", views.reinitialiser_circuit, name="reinitialiser"),
    path("demo/", views.demo_motion, name="demo"),
]