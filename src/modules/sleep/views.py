from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.utils import timezone
from django.contrib import messages
from .models import SleepLog
from core.logic.sleep_logic import rolling_averages, detect_drift, phase_shift_plan
from datetime import datetime
import pytz

@login_required
def index(request):
    return redirect("sleep:log")

@login_required
def log_sleep(request):
    if request.method == "POST":
        bed_dt_str = request.POST.get("bed_dt")
        wake_dt_str = request.POST.get("wake_dt")
        quality = request.POST.get("quality") or None
        notes = request.POST.get("notes", "")
        
        try:
            bed_dt = datetime.fromisoformat(bed_dt_str)
            wake_dt = datetime.fromisoformat(wake_dt_str)
            if timezone.is_naive(bed_dt):
                bed_dt = timezone.make_aware(bed_dt)
            if timezone.is_naive(wake_dt):
                wake_dt = timezone.make_aware(wake_dt)
            
            SleepLog.objects.create(
                user=request.user,
                bed_dt=bed_dt,
                wake_dt=wake_dt,
                quality=int(quality) if quality else None,
                notes=notes,
            )
            messages.success(request, "Sleep logged!")
            return redirect("sleep:trends")
        except Exception as e:
            messages.error(request, f"Error: {e}")
    
    now = timezone.now()
    return render(request, "sleep/log.html", {"now": now})

@login_required
def trends(request):
    user = request.user
    logs = list(SleepLog.objects.filter(user=user).order_by("-wake_dt")[:7].values("bed_dt", "wake_dt", "quality"))
    avgs = rolling_averages(logs)
    drift = detect_drift(logs)
    recent_logs = SleepLog.objects.filter(user=user).order_by("-wake_dt")[:10]
    return render(request, "sleep/trends.html", {
        "avgs": avgs,
        "drift": drift,
        "recent_logs": recent_logs,
    })

@login_required
def planner(request):
    plan = None
    if request.method == "POST":
        target_wake = request.POST.get("target_wake")
        max_shift = int(request.POST.get("max_shift", 15))
        
        logs = list(SleepLog.objects.filter(user=request.user).order_by("-wake_dt")[:7].values("bed_dt", "wake_dt"))
        avgs = rolling_averages(logs)
        current_wake = avgs.get("avg_wake_hour") or 8.0
        
        try:
            h, m = map(int, target_wake.split(":"))
            target_hour = h + m / 60
            plan = phase_shift_plan(current_wake, target_hour, max_shift)
        except Exception as e:
            messages.error(request, f"Error: {e}")
    
    return render(request, "sleep/planner.html", {"plan": plan})
