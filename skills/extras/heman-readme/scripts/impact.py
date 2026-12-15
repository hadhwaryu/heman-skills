"""Compare two fact maps from stdin and return only affected surface names."""
import json
import re
import sys

LIMIT = 65536
SURFACES = {"readme", "site", "screenshot", "video", "diagram", "guide"}


def unique_map(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError
    return data


def validate(snapshot):
    if not isinstance(snapshot, dict):
        raise ValueError
    for key, item in snapshot.items():
        if not re.fullmatch(r"[a-z][a-z0-9_-]{0,63}", key):
            raise ValueError
        if not isinstance(item, list) or len(item) != 2:
            raise ValueError
        value, uses = item
        if not isinstance(value, str) or not value.strip() or len(value) > 512:
            raise ValueError
        if not isinstance(uses, list) or not uses or not set(uses) <= SURFACES:
            raise ValueError


def compare(data):
    if not isinstance(data, list) or len(data) != 2:
        raise ValueError
    old, new = data
    validate(old)
    validate(new)
    result = {}
    for key in old.keys() | new.keys():
        before, prior = old.get(key, (None, []))
        after, current = new.get(key, (None, []))
        if before != after or set(prior) != set(current):
            result[key] = sorted(set(prior) | set(current))
    return result


if __name__ == "__main__":
    try:
        raw = sys.stdin.buffer.read(LIMIT + 1)
        if len(raw) > LIMIT:
            raise ValueError
        print(json.dumps(compare(json.loads(raw.decode(), object_pairs_hook=unique_map)),
                         sort_keys=True))
    except (ValueError, TypeError, RecursionError):
        print("Invalid impact input", file=sys.stderr)
        sys.exit(2)
