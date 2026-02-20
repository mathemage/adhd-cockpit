from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

class SleepLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sleep_logs")
    bed_dt = models.DateTimeField()
    wake_dt = models.DateTimeField()
    quality = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(5)])
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
