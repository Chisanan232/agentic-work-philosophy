def retry_payment(charge):
    """Call charge(attempt); retry once if it times out (None or TimeoutError)."""
    for attempt in (0, 1):
        try:
            result = charge(attempt)
        except TimeoutError:
            result = None
        if result is not None:
            return result
    return None
