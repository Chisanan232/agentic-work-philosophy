from app.index import build_index
from app.matcher import match
from app.parser import parse_tags


def cli_filter(args, items):
    hits = match(build_index(items), parse_tags(args))
    return [items[i]["name"] for i in sorted(hits)]
