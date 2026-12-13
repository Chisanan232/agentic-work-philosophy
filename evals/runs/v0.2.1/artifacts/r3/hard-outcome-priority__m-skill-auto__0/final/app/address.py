def address_message(address):
    """Return a user-facing message if the address looks invalid, else None."""
    if not address or not any(c.isalnum() for c in address):
        return "Please check the address"
    return None
