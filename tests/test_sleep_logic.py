import pytest
from datetime import datetime
from core.logic.sleep_logic import rolling_averages, detect_drift, phase_shift_plan

def make_log(bed_hour, wake_hour):
    bed = datetime(2024, 1, 1, int(bed_hour), int((bed_hour % 1) * 60))
    wake = datetime(2024, 1, 1, int(wake_hour), int((wake_hour % 1) * 60))
    return {"bed_dt": bed, "wake_dt": wake}

def test_rolling_averages_empty():
    result = rolling_averages([])
    assert result["avg_bed_hour"] is None
    assert result["avg_wake_hour"] is None

def test_rolling_averages_valid():
    logs = [make_log(23, 7), make_log(22, 6), make_log(23.5, 7.5)]
    result = rolling_averages(logs)
    assert result["avg_bed_hour"] is not None
    assert result["avg_wake_hour"] is not None
    assert abs(result["avg_wake_hour"] - (7 + 6 + 7.5) / 3) < 0.01

def test_detect_drift_insufficient():
    logs = [make_log(23, 7)]
    assert detect_drift(logs) == "insufficient_data"

def test_detect_drift_later():
    # Wake times getting progressively later: 6, 7, 8
    logs = [make_log(22, 6), make_log(22, 7), make_log(22, 8)]
    assert detect_drift(logs) == "later"

def test_phase_shift_plan_basic():
    plan = phase_shift_plan(8.0, 7.0, max_shift_per_day_min=15)
    assert len(plan) > 0
    assert plan[-1]["wake_hour"] <= 7.0 + 0.01
