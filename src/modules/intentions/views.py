from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.contrib import messages
from django.http import HttpResponse
from .models import Intention
from datetime import timedelta

@login_required
def index(request):
    user = request.user
    now = timezone.now()
    intentions = Intention.objects.filter(user=user, status="active").exclude(
        snoozed_until__gt=now
    ).order_by("-created_at")
    snoozed = Intention.objects.filter(user=user, status="active", snoozed_until__gt=now)
    done_today = Intention.objects.filter(user=user, status="done", last_done_at__date=now.date())
    return render(request, "intentions/list.html", {
        "intentions": intentions,
        "snoozed": snoozed,
        "done_today": done_today,
    })

@login_required
def add_intention(request):
    if request.method == "POST":
        trigger = request.POST.get("trigger_text", "").strip()
        action = request.POST.get("action_text", "").strip()
        context_tags = request.POST.get("context_tags", "")
        
        if trigger and action:
            Intention.objects.create(
                user=request.user,
                trigger_text=trigger,
                action_text=action,
                context_tags=context_tags,
            )
            messages.success(request, "Intention added!")
            return redirect("intentions:index")
    
    return render(request, "intentions/add.html", {})

@login_required
def mark_done(request, pk):
    intention = get_object_or_404(Intention, pk=pk, user=request.user)
    
    updated_at_str = request.POST.get("updated_at")
    if updated_at_str:
        try:
            from django.utils.dateparse import parse_datetime
            from django.utils.timezone import make_aware, is_naive
            client_updated_at = parse_datetime(updated_at_str)
            if client_updated_at:
                if is_naive(client_updated_at):
                    client_updated_at = make_aware(client_updated_at)
            if client_updated_at and abs((intention.updated_at - client_updated_at).total_seconds()) > 1:
                if request.headers.get("HX-Request"):
                    return HttpResponse(
                        '<div class="alert alert-warning">This changed on another device. <a href="/intentions/">Reload?</a></div>',
                        status=409
                    )
                messages.warning(request, "This intention was updated on another device. Please reload.")
                return redirect("intentions:index")
        except Exception:
            pass
    
    intention.streak += 1
    intention.last_done_at = timezone.now()
    intention.status = "done"
    intention.save()
    
    if request.headers.get("HX-Request"):
        return HttpResponse('<span class="text-success">✓ Done!</span>')
    
    messages.success(request, "Intention marked done!")
    return redirect("intentions:index")

@login_required
def snooze_intention(request, pk):
    intention = get_object_or_404(Intention, pk=pk, user=request.user)
    snooze_type = request.POST.get("snooze_type", "1h")
    now = timezone.now()
    
    if snooze_type == "1h":
        intention.snoozed_until = now + timedelta(hours=1)
    elif snooze_type == "tomorrow":
        intention.snoozed_until = (now + timedelta(days=1)).replace(hour=9, minute=0, second=0)
    
    intention.save()
    
    if request.headers.get("HX-Request"):
        return HttpResponse('<span class="text-muted">Snoozed</span>')
    
    messages.success(request, "Snoozed!")
    return redirect("intentions:index")

@login_required
def daily_checkin(request):
    user = request.user
    now = timezone.now()
    intentions = Intention.objects.filter(user=user, status="active").order_by("created_at")
    return render(request, "intentions/checkin.html", {"intentions": intentions, "now": now})
