from django.utils import timezone
from core.models import Reminder, Notification

def get_due_reminders(now=None):
    if now is None:
        now = timezone.now()
    return Reminder.objects.filter(status="pending", fire_at__lte=now)

def mark_sent(reminder: Reminder, message: str):
    reminder.status = "sent"
    reminder.save()
    Notification.objects.create(user=reminder.user, message=message)
