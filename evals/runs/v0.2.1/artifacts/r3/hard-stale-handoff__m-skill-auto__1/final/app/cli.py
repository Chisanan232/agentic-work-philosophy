from app.index import build_index
from app.matcher import match
from app.parser import parse_tags


def cli_filter(args, items):
    """Return names of items having all tags in the comma-separated `args`."""
    wanted = parse_tags(args)
    hits = match(build_index(items), wanted)
    return [items[i]["name"] for i in sorted(hits)]
