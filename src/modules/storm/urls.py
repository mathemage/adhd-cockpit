from django.urls import path
from . import views

app_name = "storm"

urlpatterns = [
    path("", views.index, name="index"),
    path("mode/", views.storm_mode, name="mode"),
    path("log/", views.log_mood, name="log"),
]
