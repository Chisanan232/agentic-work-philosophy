from app.util import _parse_fraction


def export(rows):
    return [{"id": r["id"], "ratio": _parse_fraction(r["ratio"])} for r in rows]
