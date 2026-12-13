def retry_payment(charge):
    """Call charge(attempt); a None result means timeout. Retry once."""
    result = charge(0)
    if result is None:
        result = charge(1)
    return result
