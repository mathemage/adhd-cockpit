import pytest
from core.logic.coach_logic import get_coach_suggestions

def test_get_coach_suggestions_no_data():
    suggestions = get_coach_suggestions()
    assert len(suggestions) >= 1
    # With no data, should return "All Clear"
    assert suggestions[0]["title"] == "All Clear!"

def test_get_coach_suggestions_sleep_drift_later():
    suggestions = get_coach_suggestions(sleep_drift="later")
    titles = [s["title"] for s in suggestions]
    assert "Sleep Drift Detected" in titles

def test_get_coach_suggestions_max_3():
    suggestions = get_coach_suggestions(
        sleep_drift="later",
        high_error_tags=["writing", "coding"],
        overdue_intentions=5,
        high_arousal_trend=True,
    )
    assert len(suggestions) <= 3
