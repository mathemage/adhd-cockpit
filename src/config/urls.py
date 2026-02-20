from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("estimation/", include("modules.estimation.urls")),
    path("sleep/", include("modules.sleep.urls")),
    path("intentions/", include("modules.intentions.urls")),
    path("storm/", include("modules.storm.urls")),
    path("runway/", include("modules.runway.urls")),
    path("", include("cockpit.urls")),
]
