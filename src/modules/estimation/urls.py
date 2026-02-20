from django.urls import path
from . import views

app_name = "estimation"

urlpatterns = [
    path("", views.index, name="index"),
    path("start/", views.session_start, name="session_start"),
    path("session/<int:pk>/", views.session_live, name="session_live"),
    path("session/<int:pk>/end/", views.session_end, name="session_end"),
    path("session/<int:pk>/countdown/", views.session_countdown, name="session_countdown"),
    path("stats/", views.stats, name="stats"),
]
