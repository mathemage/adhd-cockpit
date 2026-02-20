import pytest
from core.logic.estimation_logic import update_multiplier, suggested_estimate

def test_update_multiplier_basic():
    result = update_multiplier(1.0, 30, 25, alpha=0.2)
    # ratio = 30/25 = 1.2, result = 0.8*1.0 + 0.2*1.2 = 0.8 + 0.24 = 1.04
    assert abs(result - 1.04) < 0.001

def test_update_multiplier_alpha_boundary():
    result = update_multiplier(1.0, 25, 25, alpha=0.0)
    assert result == 1.0

def test_suggested_estimate_rounding():
    # 25 * 1.3 = 32.5 -> round to nearest 5 = 35
    result = suggested_estimate(25, 1.3)
    assert result == 35

def test_suggested_estimate_minimum():
    # very small base * small multiplier should be at least 5
    result = suggested_estimate(1, 0.1)
    assert result == 5

def test_update_multiplier_zero_estimate():
    result = update_multiplier(1.5, 30, 0)
    assert result == 1.5
