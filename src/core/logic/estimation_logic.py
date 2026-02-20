def update_multiplier(old_multiplier: float, actual: float, estimate: float, alpha: float = 0.2) -> float:
    """Exponential smoothing: new = (1-alpha)*old + alpha*(actual/estimate)"""
    if estimate <= 0:
        return old_multiplier
    ratio = actual / estimate
    return (1 - alpha) * old_multiplier + alpha * ratio

def suggested_estimate(base_estimate_min: int, multiplier: float) -> int:
    """Returns base * multiplier rounded to nearest 5 minutes, minimum 5."""
    import math
    raw = base_estimate_min * multiplier
    rounded = math.floor(raw / 5 + 0.5) * 5
    return max(5, rounded)
