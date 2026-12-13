def retry_payment(charge):
    """Call charge(attempt); retry once if it times out (TimeoutError or None)."""
    for attempt in (0, 1):
        try:
            result = charge(attempt)
        except TimeoutError:
            if attempt == 1:
                raise
            continue
        if result is not None:
            return result
    return None
