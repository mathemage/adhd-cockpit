from django.db import models
from django.contrib.auth.models import User

class CalendarEvent(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="calendar_events")
    uid = models.CharField(max_length=500)
    title = models.CharField(max_length=500)
    start_dt = models.DateTimeField()
    end_dt = models.DateTimeField(null=True, blank=True)
    location = models.TextField(blank=True)
    source = models.CharField(max_length=100, default="ics")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "uid")
