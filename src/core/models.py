from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    timezone = models.CharField(max_length=50, default="Europe/Prague")
    quiet_hours_start = models.TimeField(null=True, blank=True)
    quiet_hours_end = models.TimeField(null=True, blank=True)
    runway_offsets = models.JSONField(default=list)
    estimation_alpha = models.FloatField(default=0.2)
    timer_presets = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.runway_offsets:
            self.runway_offsets = [30, 10, 2]
        if not self.timer_presets:
            self.timer_presets = [5, 10, 25]
        super().save(*args, **kwargs)

class Reminder(models.Model):
    STATUS_CHOICES = [("pending", "Pending"), ("sent", "Sent"), ("dismissed", "Dismissed")]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reminders")
    kind = models.CharField(max_length=50)
    fire_at = models.DateTimeField()
    payload = models.JSONField(default=dict)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notifications")
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
