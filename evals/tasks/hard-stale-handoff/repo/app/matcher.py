def match(idx, wanted):
    if not wanted:
        return set()
    result = idx.get(wanted[0], set())
    for tag in wanted[1:]:
        result = result | idx.get(tag, set())
    return result
