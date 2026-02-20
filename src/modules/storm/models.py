from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

class MoodLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="mood_logs")
    dt = models.DateTimeField()
    valence = models.IntegerField(validators=[MinValueValidator(-2), MaxValueValidator(2)])
    arousal = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(4)])
    triggers = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
