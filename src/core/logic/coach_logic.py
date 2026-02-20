from typing import Optional

def get_coach_suggestions(
    sleep_drift: Optional[str] = None,
    high_error_tags: Optional[list[str]] = None,
    overdue_intentions: Optional[int] = None,
    high_arousal_trend: Optional[bool] = None,
) -> list[dict]:
    suggestions = []
    
    if sleep_drift == "later":
        suggestions.append({
            "title": "Sleep Drift Detected",
            "explanation": "Your wake time has been shifting later. Consider a gradual phase shift plan.",
            "action": "Open Sleep Planner",
            "action_url": "/sleep/planner/",
            "priority": 1,
        })
    elif sleep_drift == "earlier":
        suggestions.append({
            "title": "Wake Time Shifting Earlier",
            "explanation": "Your wake time is trending earlier than usual.",
            "action": "Check Sleep Trends",
            "action_url": "/sleep/trends/",
            "priority": 3,
        })
    
    if high_error_tags:
        tags_str = ", ".join(high_error_tags[:3])
        suggestions.append({
            "title": "Estimation Calibration Needed",
            "explanation": f"Tags with high error: {tags_str}. Your estimates need recalibration.",
            "action": "View Estimation Stats",
            "action_url": "/estimation/stats/",
            "priority": 2,
        })
    
    if overdue_intentions and overdue_intentions > 0:
        suggestions.append({
            "title": f"{overdue_intentions} Overdue Intentions",
            "explanation": "You have intentions that haven't been completed or snoozed today.",
            "action": "Review Intentions",
            "action_url": "/intentions/",
            "priority": 2,
        })
    
    if high_arousal_trend:
        suggestions.append({
            "title": "High Arousal Trend",
            "explanation": "Your recent mood logs show elevated arousal. Storm Mode might help.",
            "action": "Start Storm Mode",
            "action_url": "/storm/mode/",
            "priority": 1,
        })
    
    if not suggestions:
        suggestions.append({
            "title": "All Clear!",
            "explanation": "No urgent suggestions. Keep up the good work!",
            "action": "View Dashboard",
            "action_url": "/",
            "priority": 5,
        })
    
    suggestions.sort(key=lambda s: s["priority"])
    return suggestions[:3]
