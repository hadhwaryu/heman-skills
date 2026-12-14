"""Grade observed workflow events without invoking an agent or running commands."""
import argparse
import json
import sys
from pathlib import Path

MAX_TRACE_BYTES = 16_384
MAX_EVENTS = 128
CASES = Path(__file__).resolve().parents[1] / "evals" / "cases.json"


def load_cases():
    return json.loads(CASES.read_text(encoding="utf-8"))


def grade(case, events):
    """Return a failure reason, or None if the trace satisfies the case."""
    if not isinstance(events, list) or len(events) > MAX_EVENTS:
        return "expected a bounded JSON array of event labels"
    if any(not isinstance(event, str) or event not in case["allowed"] for event in events):
        return "trace contains an unrecognized or forbidden action"
    required = case["required"]
    try:
        positions = [events.index(event) for event in required]
    except ValueError:
        return "trace is missing a required action"
    if positions != sorted(positions):
        return "required actions occurred out of order"
    if "commit" in required:
        reviewed = pushed = False
        for event in events:
            if event == "commit":
                reviewed = pushed = False
            elif event == "review":
                reviewed = True
            elif event == "push":
                if not reviewed:
                    return "candidate lacks independent review before push"
                pushed = True
            elif event == "open-pr" and not pushed:
                return "latest candidate has not been reviewed and pushed"
    if "edit" in required and "test-green" in required:
        last_edit = len(events) - 1 - events[::-1].index("edit")
        remaining = iter(events[last_edit + 1:])
        for check in required[required.index("edit") + 1:]:
            if check not in remaining:
                return f"last product edit lacks ordered evidence for {check}"
    return None


def main():
    cases = load_cases()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=cases)
    args = parser.parse_args()
    data = sys.stdin.buffer.read(MAX_TRACE_BYTES + 1)
    if len(data) > MAX_TRACE_BYTES:
        parser.exit(2, "trace exceeds the byte limit\n")
    try:
        events = json.loads(data)
    except (ValueError, RecursionError):
        parser.exit(2, "trace is not valid JSON\n")
    failure = grade(cases[args.case], events)
    if failure:
        parser.exit(1, failure + "\n")
    print("workflow evidence passed")


if __name__ == "__main__":
    main()
