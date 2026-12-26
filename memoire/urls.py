from django.urls import path
from . import views

app_name = "memoire"

urlpatterns = [
    path("", views.index, name="index"),
    path("reinitialiser/", views.reinitialiser_circuit, name="reinitialiser"),
    path("demo/", views.demo_motion, name="demo"),
]