def compare(prev, current, threshold=10.0):
    """
    Compare current run time against previous.
    threshold: percent change above which a regression WARNING is raised.
    Returns (status, diff_percent, is_regression)
    """
    if prev is None:
        return "First Run", 0.0, False

    diff = ((current - prev) / prev) * 100

    if diff < 0:
        status = f"✅ Faster"
    elif diff <= threshold:
        status = f"🟡 Slower (within threshold)"
    else:
        status = f"🔴 REGRESSION DETECTED"

    is_regression = diff > threshold
    return status, diff, is_regression