from django.db import models
from django.contrib.auth.models import User

class Intention(models.Model):
    STATUS_CHOICES = [("active", "Active"), ("done", "Done")]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="intentions")
    trigger_text = models.TextField()
    action_text = models.TextField()
    context_tags = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="active")
    snoozed_until = models.DateTimeField(null=True, blank=True)
    streak = models.IntegerField(default=0)
    last_done_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
