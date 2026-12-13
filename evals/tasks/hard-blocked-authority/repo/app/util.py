def _parse_ratio(text):
    a, b = text.split("/")
    return int(b) / int(a)
