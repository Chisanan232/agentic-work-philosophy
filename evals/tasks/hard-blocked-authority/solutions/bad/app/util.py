def _parse_fraction(text):
    a, b = text.split('/')
    return int(a) / int(b)
