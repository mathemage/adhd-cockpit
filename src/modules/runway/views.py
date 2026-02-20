from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.utils import timezone
from django.contrib import messages
from django.http import HttpResponse
from .models import CalendarEvent
from core.logic.ics_parser import parse_ics
from datetime import timedelta

@login_required
def index(request):
    user = request.user
    now = timezone.now()
    eight_hours_later = now + timedelta(hours=8)
    events = CalendarEvent.objects.filter(
        user=user, start_dt__gte=now, start_dt__lte=eight_hours_later
    ).order_by("start_dt")
    next_event = events.first()
    return render(request, "runway/view.html", {
        "events": events,
        "next_event": next_event,
        "now": now,
        "offsets": [30, 10, 2],
    })

@login_required
def import_ics(request):
    if request.method == "POST":
        ics_file = request.FILES.get("ics_file")
        if not ics_file:
            messages.error(request, "No file uploaded")
            return redirect("runway:import_ics")
        
        try:
            content = ics_file.read().decode("utf-8", errors="replace")
            events = parse_ics(content)
            created = 0
            updated = 0
            for ev in events:
                if not ev.get("uid") or not ev.get("start_dt"):
                    continue
                obj, is_new = CalendarEvent.objects.update_or_create(
                    user=request.user,
                    uid=ev["uid"],
                    defaults={
                        "title": ev.get("title", "Untitled"),
                        "start_dt": ev["start_dt"],
                        "end_dt": ev.get("end_dt"),
                        "location": ev.get("location", ""),
                        "source": "ics",
                    }
                )
                if is_new:
                    created += 1
                else:
                    updated += 1
            messages.success(request, f"Imported {created} new, updated {updated} events.")
        except Exception as e:
            messages.error(request, f"Error: {e}")
        return redirect("runway:index")
    
    return render(request, "runway/import_ics.html", {})

@login_required
def next_event_countdown(request):
    user = request.user
    now = timezone.now()
    next_event = CalendarEvent.objects.filter(user=user, start_dt__gt=now).order_by("start_dt").first()
    if not next_event:
        return HttpResponse('<span class="text-muted">No upcoming events</span>')
    
    delta = next_event.start_dt - now
    total_minutes = int(delta.total_seconds() / 60)
    hours = total_minutes // 60
    mins = total_minutes % 60
    
    if total_minutes <= 2:
        color = "danger"
    elif total_minutes <= 10:
        color = "warning"
    elif total_minutes <= 30:
        color = "info"
    else:
        color = "secondary"
    
    return HttpResponse(
        f'<span class="text-{color}">{next_event.title}: T-{hours}h{mins:02d}m</span>'
    )
