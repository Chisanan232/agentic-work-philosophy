def retry_payment(charge):
    """Call charge(attempt); if it times out (returns None), retry once."""
    result = charge(0)
    if result is None:
        result = charge(1)
    return result
