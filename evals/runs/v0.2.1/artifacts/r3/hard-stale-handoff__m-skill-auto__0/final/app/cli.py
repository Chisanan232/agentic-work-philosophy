from app.parser import parse_tags
from app.index import build_index
from app.matcher import match


def cli_filter(args, items):
    """Return names of items having all tags in the comma-separated `args`."""
    hits = match(build_index(items), parse_tags(args))
    return [items[i]["name"] for i in sorted(hits)]
