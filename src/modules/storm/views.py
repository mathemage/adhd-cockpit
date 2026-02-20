from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.utils import timezone
from django.contrib import messages
from .models import MoodLog

@login_required
def index(request):
    user = request.user
    last_mood = MoodLog.objects.filter(user=user).order_by("-dt").first()
    recent = MoodLog.objects.filter(user=user).order_by("-dt")[:5]
    return render(request, "storm/index.html", {
        "last_mood": last_mood,
        "recent": recent,
    })

@login_required
def storm_mode(request):
    return render(request, "storm/mode.html", {})

@login_required
def log_mood(request):
    if request.method == "POST":
        valence = int(request.POST.get("valence", 0))
        arousal = int(request.POST.get("arousal", 2))
        triggers = request.POST.get("triggers", "")
        notes = request.POST.get("notes", "")
        
        MoodLog.objects.create(
            user=request.user,
            dt=timezone.now(),
            valence=valence,
            arousal=arousal,
            triggers=triggers,
            notes=notes,
        )
        messages.success(request, "Mood logged!")
        return redirect("storm:index")
    
    return render(request, "storm/log.html", {})
