def address_message(address):
    """Return a clear user message when the address is invalid, else None."""
    if not address or not any(c.isalnum() for c in address):
        return "Please check the address"
    return None
