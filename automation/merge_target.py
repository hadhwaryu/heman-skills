"""Compare a trusted merge grant to live GitHub pull request identity."""
import argparse
import json
import re
import sys
from pathlib import Path

SHA = re.compile(r"[0-9a-f]{40}\Z")


def matches_target(grant, pull):
    try:
        return (
            type(grant["repository_id"]) is int and grant["repository_id"] > 0
            and type(grant["number"]) is int and grant["number"] > 0
            and pull["number"] == grant["number"]
            and pull["state"] == "open" and pull["draft"] is False
            and grant["head_ref"] != grant["base_ref"]
            and all(
                isinstance(grant[f"{side}_ref"], str) and bool(grant[f"{side}_ref"])
                and SHA.fullmatch(grant[f"{side}_sha"]) is not None
                and pull[side]["repo"]["id"] == grant["repository_id"]
                and pull[side]["ref"] == grant[f"{side}_ref"]
                and pull[side]["sha"] == grant[f"{side}_sha"]
                for side in ("base", "head")
            )
        )
    except (KeyError, TypeError):
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("grant", type=Path)
    args = parser.parse_args()
    try:
        allowed = matches_target(json.loads(args.grant.read_text()), json.load(sys.stdin))
    except (OSError, ValueError):
        allowed = False
    print("target matches" if allowed else "target denied")
    return 0 if allowed else 1


if __name__ == "__main__":
    raise SystemExit(main())
