from django.urls import path
from . import views

app_name = "runway"

urlpatterns = [
    path("", views.index, name="index"),
    path("import/", views.import_ics, name="import_ics"),
    path("countdown/", views.next_event_countdown, name="countdown"),
]
