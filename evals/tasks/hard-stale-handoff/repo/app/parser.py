def parse_tags(text):
    return [t.strip().lower() for t in text.split(",") if t.strip()]
