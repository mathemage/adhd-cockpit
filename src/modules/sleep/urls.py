from django.urls import path
from . import views

app_name = "sleep"

urlpatterns = [
    path("", views.index, name="index"),
    path("log/", views.log_sleep, name="log"),
    path("trends/", views.trends, name="trends"),
    path("planner/", views.planner, name="planner"),
]
