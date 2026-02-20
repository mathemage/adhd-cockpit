from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.http import HttpResponse
from django.contrib import messages
from .models import TaskTag, WorkSession, TagCalibration
from core.logic.estimation_logic import update_multiplier, suggested_estimate
import json

@login_required
def index(request):
    user = request.user
    now = timezone.now()
    today_sessions = WorkSession.objects.filter(user=user, started_at__date=now.date()).order_by("-started_at")
    active_session = WorkSession.objects.filter(user=user, ended_at__isnull=True).order_by("-started_at").first()
    tags = TaskTag.objects.filter(user=user)
    return render(request, "estimation/index.html", {
        "today_sessions": today_sessions,
        "active_session": active_session,
        "tags": tags,
    })

@login_required
def session_start(request):
    user = request.user
    tags = TaskTag.objects.filter(user=user)
    
    if request.method == "POST":
        tag_id = request.POST.get("tag_id")
        tag = None
        if tag_id:
            tag = get_object_or_404(TaskTag, pk=tag_id, user=user)
        
        tag_name = request.POST.get("tag_name", "").strip()
        if tag_name and not tag:
            tag, _ = TaskTag.objects.get_or_create(user=user, name=tag_name)
        
        estimate_min = int(request.POST.get("estimate_min", 25))
        
        session = WorkSession.objects.create(
            user=user,
            tag=tag,
            estimate_min=estimate_min,
            started_at=timezone.now(),
        )
        return redirect("estimation:session_live", pk=session.pk)
    
    tag_suggestions = {}
    for tag in tags:
        cal = TagCalibration.objects.filter(user=user, tag=tag).first()
        multiplier = cal.multiplier if cal else 1.0
        tag_suggestions[tag.pk] = suggested_estimate(tag.base_estimate_min, multiplier)
    
    return render(request, "estimation/session_start.html", {
        "tags": tags,
        "tag_suggestions_json": json.dumps(tag_suggestions),
        "default_estimate": 25,
    })

@login_required
def session_live(request, pk):
    session = get_object_or_404(WorkSession, pk=pk, user=request.user)
    if session.ended_at:
        return redirect("estimation:index")
    now = timezone.now()
    elapsed = (now - session.started_at).total_seconds()
    remaining = max(0, session.estimate_min * 60 - elapsed)
    return render(request, "estimation/session_live.html", {
        "session": session,
        "remaining": int(remaining),
        "elapsed": int(elapsed),
    })

@login_required
def session_countdown(request, pk):
    session = get_object_or_404(WorkSession, pk=pk, user=request.user)
    if session.ended_at:
        return HttpResponse('<span class="text-success">Done!</span>')
    now = timezone.now()
    elapsed = (now - session.started_at).total_seconds()
    remaining = max(0, session.estimate_min * 60 - elapsed)
    mins = int(remaining) // 60
    secs = int(remaining) % 60
    color = "danger" if remaining <= 0 else "primary"
    return HttpResponse(f'<span class="text-{color} fs-3">{mins:02d}:{secs:02d}</span>')

@login_required
def session_end(request, pk):
    session = get_object_or_404(WorkSession, pk=pk, user=request.user)
    
    if request.method == "POST":
        actual_min = request.POST.get("actual_min")
        interruptions = int(request.POST.get("interruptions", 0))
        notes = request.POST.get("notes", "")
        
        session.ended_at = timezone.now()
        session.interruptions = interruptions
        session.notes = notes
        
        if actual_min:
            actual_min = int(actual_min)
            session.actual_min = actual_min
            
            if session.tag:
                alpha = 0.2
                try:
                    profile = request.user.profile
                    alpha = profile.estimation_alpha
                except Exception:
                    pass
                
                cal, _ = TagCalibration.objects.get_or_create(
                    user=request.user, tag=session.tag,
                    defaults={"multiplier": 1.0}
                )
                cal.multiplier = update_multiplier(cal.multiplier, actual_min, session.estimate_min, alpha)
                cal.save()
        
        session.save()
        messages.success(request, "Session ended!")
        return redirect("estimation:stats")
    
    return render(request, "estimation/session_end.html", {"session": session})

@login_required
def stats(request):
    user = request.user
    tags = TaskTag.objects.filter(user=user)
    stats_data = []
    for tag in tags:
        cal = TagCalibration.objects.filter(user=user, tag=tag).first()
        multiplier = cal.multiplier if cal else 1.0
        session_count = WorkSession.objects.filter(user=user, tag=tag).count()
        completed = WorkSession.objects.filter(user=user, tag=tag, actual_min__isnull=False).count()
        stats_data.append({
            "tag": tag,
            "multiplier": round(multiplier, 2),
            "session_count": session_count,
            "completed": completed,
            "suggested_estimate": suggested_estimate(tag.base_estimate_min, multiplier),
        })
    return render(request, "estimation/stats.html", {"stats_data": stats_data})
