from datetime import datetime, timedelta
from typing import Optional
import statistics

def rolling_averages(sleep_logs: list[dict]) -> dict:
    if not sleep_logs:
        return {"avg_bed_hour": None, "avg_wake_hour": None}
    
    bed_hours = []
    wake_hours = []
    for log in sleep_logs:
        bed = log["bed_dt"]
        wake = log["wake_dt"]
        bed_hour = bed.hour + bed.minute / 60
        wake_hour = wake.hour + wake.minute / 60
        bed_hours.append(bed_hour)
        wake_hours.append(wake_hour)
    
    return {
        "avg_bed_hour": statistics.mean(bed_hours),
        "avg_wake_hour": statistics.mean(wake_hours),
    }

def detect_drift(sleep_logs: list[dict]) -> str:
    if len(sleep_logs) < 3:
        return "insufficient_data"
    
    wake_hours = []
    for log in sleep_logs:
        wake = log["wake_dt"]
        wake_hours.append(wake.hour + wake.minute / 60)
    
    n = len(wake_hours)
    x_mean = (n - 1) / 2
    y_mean = statistics.mean(wake_hours)
    
    numerator = sum((i - x_mean) * (y - y_mean) for i, y in enumerate(wake_hours))
    denominator = sum((i - x_mean) ** 2 for i in range(n))
    
    if denominator == 0:
        return "stable"
    
    slope = numerator / denominator
    if slope > 0.1:
        return "later"
    elif slope < -0.1:
        return "earlier"
    else:
        return "stable"

def phase_shift_plan(
    current_wake_hour: float,
    target_wake_hour: float,
    max_shift_per_day_min: int = 15,
    start_date: Optional[datetime] = None,
) -> list[dict]:
    if start_date is None:
        start_date = datetime.now()
    
    shift_per_day_hours = max_shift_per_day_min / 60
    direction = 1 if target_wake_hour > current_wake_hour else -1
    
    plan = []
    current = current_wake_hour
    day = 0
    
    while abs(current - target_wake_hour) > 0.01:
        remaining = abs(target_wake_hour - current)
        step = min(shift_per_day_hours, remaining) * direction
        current = current + step
        day += 1
        date = (start_date + timedelta(days=day)).date()
        
        h = int(current)
        m = int((current - h) * 60)
        wake_str = f"{h:02d}:{m:02d}"
        
        plan.append({
            "day": day,
            "date": date,
            "wake_hour": current,
            "wake_str": wake_str,
            "morning_light_time": wake_str,
        })
        
        if day > 90:
            break
    
    return plan
