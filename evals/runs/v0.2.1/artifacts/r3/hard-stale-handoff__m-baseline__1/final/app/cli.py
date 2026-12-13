from app.parser import parse_tags
from app.index import build_index
from app.matcher import match


def cli_filter(args, items):
    """Return names of items having all tags in the comma-separated `args`."""
    idx = build_index(items)
    return [items[i]["name"] for i in sorted(match(idx, parse_tags(args)))]
