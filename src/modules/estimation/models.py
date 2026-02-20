from django.db import models
from django.contrib.auth.models import User

class TaskTag(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="task_tags")
    name = models.CharField(max_length=100)
    base_estimate_min = models.IntegerField(default=25)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "name")

class WorkSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="work_sessions")
    tag = models.ForeignKey(TaskTag, on_delete=models.SET_NULL, null=True, blank=True, related_name="sessions")
    estimate_min = models.IntegerField()
    actual_min = models.IntegerField(null=True, blank=True)
    interruptions = models.IntegerField(default=0)
    started_at = models.DateTimeField()
    ended_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class TagCalibration(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="tag_calibrations")
    tag = models.ForeignKey(TaskTag, on_delete=models.CASCADE, related_name="calibrations")
    multiplier = models.FloatField(default=1.0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "tag")
