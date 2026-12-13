def retry_payment(charge):
    """Call charge(attempt); on a timeout (None result or TimeoutError) retry once."""
    for attempt in (0, 1):
        try:
            result = charge(attempt)
        except TimeoutError:
            result = None
        if result is not None:
            return result
    return None
