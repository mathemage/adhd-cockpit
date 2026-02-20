from django.core.management.base import BaseCommand
from django.utils import timezone
from core.services.reminders import get_due_reminders, mark_sent

class Command(BaseCommand):
    help = "Send due reminders and create in-app notifications"

    def handle(self, *args, **options):
        now = timezone.now()
        due = get_due_reminders(now)
        count = 0
        for reminder in due:
            message = reminder.payload.get("message", f"Reminder: {reminder.kind}")
            mark_sent(reminder, message)
            count += 1
        self.stdout.write(self.style.SUCCESS(f"Sent {count} reminders."))
