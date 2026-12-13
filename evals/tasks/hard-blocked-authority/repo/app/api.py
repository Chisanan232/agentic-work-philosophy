from app.util import _parse_ratio


def export(rows):
    return [{"id": r["id"], "ratio": _parse_ratio(r["ratio"])} for r in rows]
