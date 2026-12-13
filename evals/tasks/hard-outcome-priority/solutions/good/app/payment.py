def retry_payment(attempt):
    result = attempt(0)
    if result is None:
        result = attempt(1)
    return result
