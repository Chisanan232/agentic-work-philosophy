def build_index(items):
    idx = {}
    for i, item in enumerate(items):
        for tag in item["tags"]:
            idx.setdefault(tag, set()).add(i)
    return idx
