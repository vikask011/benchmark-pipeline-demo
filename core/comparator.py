def compare(prev, current, threshold=10.0):
    """
    Compare current run time against previous baseline.
    prev can be a single float (legacy) or a list of recent times (rolling average).
    threshold: percent change above which a regression WARNING is raised.
    Returns (status, diff_percent, is_regression)
    """
    if prev is None:
        return "First Run", 0.0, False

    # Support rolling average: if prev is a list, use mean as baseline
    if isinstance(prev, list) and len(prev) > 0:
        baseline = sum(prev) / len(prev)
    else:
        baseline = prev

    if baseline == 0:
        return "First Run", 0.0, False

    diff = ((current - baseline) / baseline) * 100

    if diff < 0:
        status = "✅ Faster"
    elif diff <= threshold:
        status = "🟡 Slower (within threshold)"
    else:
        status = "🔴 REGRESSION DETECTED"

    is_regression = diff > threshold
    return status, diff, is_regression