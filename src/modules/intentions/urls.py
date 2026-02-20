from django.urls import path
from . import views

app_name = "intentions"

urlpatterns = [
    path("", views.index, name="index"),
    path("add/", views.add_intention, name="add"),
    path("<int:pk>/done/", views.mark_done, name="mark_done"),
    path("<int:pk>/snooze/", views.snooze_intention, name="snooze"),
    path("checkin/", views.daily_checkin, name="checkin"),
]
