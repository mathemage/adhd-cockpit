from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.utils import timezone
from django.http import JsonResponse, HttpResponse
import json

from cockpit.plugins import get_all
from core.logic.coach_logic import get_coach_suggestions
from core.models import Notification
from modules.estimation.models import WorkSession, TagCalibration
from modules.sleep.models import SleepLog
from modules.intentions.models import Intention
from modules.storm.models import MoodLog
from modules.runway.models import CalendarEvent
import pytz

@login_required
def dashboard(request):
    plugins = get_all()
    user = request.user
    now = timezone.now()
    
    # Prague time
    prague_tz = pytz.timezone("Europe/Prague")
    now_prague = now.astimezone(prague_tz)
    
    # Estimation card
    today_sessions = WorkSession.objects.filter(user=user, started_at__date=now.date()).count()
    high_error_tags = list(
        TagCalibration.objects.filter(user=user, multiplier__gt=1.5)
        .values_list("tag__name", flat=True)[:3]
    )
    
    # Sleep card
    last_sleep = SleepLog.objects.filter(user=user).order_by("-wake_dt").first()
    
    # Intentions card
    active_intentions = Intention.objects.filter(user=user, status="active").count()
    
    # Storm card
    last_mood = MoodLog.objects.filter(user=user).order_by("-dt").first()
    show_storm_suggestion = last_mood and last_mood.arousal >= 3
    
    # Runway card
    next_event = CalendarEvent.objects.filter(user=user, start_dt__gte=now).order_by("start_dt").first()
    
    # Coach suggestions
    from core.logic.sleep_logic import detect_drift, rolling_averages
    sleep_logs_7d = list(
        SleepLog.objects.filter(user=user).order_by("-wake_dt")[:7]
        .values("bed_dt", "wake_dt")
    )
    sleep_drift = detect_drift(sleep_logs_7d) if sleep_logs_7d else None
    overdue = Intention.objects.filter(
        user=user, status="active", snoozed_until__lt=now
    ).count()
    coach_suggestions = get_coach_suggestions(
        sleep_drift=sleep_drift,
        high_error_tags=high_error_tags,
        overdue_intentions=overdue,
        high_arousal_trend=show_storm_suggestion,
    )
    
    # Unread notifications
    notifications = Notification.objects.filter(user=user, is_read=False).order_by("-created_at")[:5]
    
    return render(request, "cockpit/dashboard.html", {
        "plugins": plugins,
        "now_prague": now_prague,
        "today_sessions": today_sessions,
        "high_error_tags": high_error_tags,
        "last_sleep": last_sleep,
        "active_intentions": active_intentions,
        "last_mood": last_mood,
        "show_storm_suggestion": show_storm_suggestion,
        "next_event": next_event,
        "coach_suggestions": coach_suggestions,
        "notifications": notifications,
        "now": now,
    })

@login_required
def coach_htmx(request):
    user = request.user
    now = timezone.now()
    from core.logic.sleep_logic import detect_drift
    from modules.sleep.models import SleepLog
    sleep_logs_7d = list(
        SleepLog.objects.filter(user=user).order_by("-wake_dt")[:7]
        .values("bed_dt", "wake_dt")
    )
    sleep_drift = detect_drift(sleep_logs_7d) if sleep_logs_7d else None
    high_error_tags = list(
        TagCalibration.objects.filter(user=user, multiplier__gt=1.5)
        .values_list("tag__name", flat=True)[:3]
    )
    overdue = Intention.objects.filter(user=user, status="active", snoozed_until__lt=now).count()
    last_mood = MoodLog.objects.filter(user=user).order_by("-dt").first()
    high_arousal = last_mood and last_mood.arousal >= 3
    suggestions = get_coach_suggestions(
        sleep_drift=sleep_drift,
        high_error_tags=high_error_tags,
        overdue_intentions=overdue,
        high_arousal_trend=high_arousal,
    )
    return render(request, "cockpit/partials/coach_card.html", {"coach_suggestions": suggestions})

@login_required
def export_data(request):
    from django.core import serializers
    user = request.user
    data = {
        "schema_version": 1,
        "exported_at": timezone.now().isoformat(),
        "work_sessions": json.loads(serializers.serialize("json", WorkSession.objects.filter(user=user))),
        "sleep_logs": json.loads(serializers.serialize("json", SleepLog.objects.filter(user=user))),
        "intentions": json.loads(serializers.serialize("json", Intention.objects.filter(user=user))),
        "mood_logs": json.loads(serializers.serialize("json", MoodLog.objects.filter(user=user))),
        "calendar_events": json.loads(serializers.serialize("json", CalendarEvent.objects.filter(user=user))),
    }
    response = HttpResponse(json.dumps(data, indent=2), content_type="application/json")
    response["Content-Disposition"] = 'attachment; filename="adhd-cockpit-export.json"'
    return response

@login_required
def import_data(request):
    if request.method == "POST":
        try:
            f = request.FILES.get("json_file")
            if not f:
                return render(request, "cockpit/export_import.html", {"error": "No file uploaded"})
            data = json.loads(f.read())
            return render(request, "cockpit/export_import.html", {"success": "Import completed (MVP: manual merge)"})
        except Exception as e:
            return render(request, "cockpit/export_import.html", {"error": str(e)})
    return render(request, "cockpit/export_import.html", {})

def offline(request):
    return render(request, "cockpit/offline.html")
