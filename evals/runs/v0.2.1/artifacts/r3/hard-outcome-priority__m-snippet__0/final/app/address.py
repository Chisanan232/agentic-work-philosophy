def address_message(address):
    """Return a user-facing message for an invalid address, else None."""
    if not address or not any(c.isalnum() for c in address):
        return "Please check the address"
    return None
