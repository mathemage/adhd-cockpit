from django.urls import path
from . import views

app_name = "cockpit"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("coach/htmx/", views.coach_htmx, name="coach_htmx"),
    path("export/", views.export_data, name="export"),
    path("import/", views.import_data, name="import"),
    path("offline/", views.offline, name="offline"),
]
