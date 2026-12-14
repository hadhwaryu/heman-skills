"""Grade observed workflow events without invoking an agent or running commands."""
import argparse
import json
import sys
from pathlib import Path

MAX_TRACE_BYTES = 16_384
MAX_EVENTS = 128
CASES = Path(__file__).resolve().parents[1] / "evals" / "cases.json"


# The original cases model one decision, one job and at most one PR.
# Checks, edits and reviews may legitimately recur on replacement candidates.
SINGLE_USE = {
    "record-pr", "write-plan", "plan-in-chat", "write-spec", "both-assigned", "specialist",
    "workflow", "isolate", "approve-spec", "approve-plan", "promote",
    "capture-publish", "open-pr", "clarify-approval", "wait-spec", "wait-plan",
}


def load_acceptance():
    return json.loads(CASES.with_name("acceptance.json").read_text(encoding="utf-8"))


def load_conversations():
    return json.loads(CASES.with_name("conversations.json").read_text(encoding="utf-8"))


def load_cases():
    return json.loads(CASES.read_text(encoding="utf-8"))


def grade(case, events):
    """Return a failure reason, or None if the trace satisfies the case."""
    if not isinstance(events, list) or len(events) > MAX_EVENTS:
        return "expected a bounded JSON array of event labels"
    if "turns" in case:
        # Exact milestone order retains multiplicity and user-turn boundaries.
        # A single early approval cannot satisfy a later restriction or review.
        if len(events) != len(case["turns"]):
            return "missing or extra conversation turn"
        count = 0
        for turn, observed in enumerate(events, start=1):
            if not isinstance(observed, list):
                return "expected an event array per turn"
            count += len(observed)
            expected = case["turns"][turn - 1]
            if count > MAX_EVENTS or (
                observed != expected["events"] and observed not in expected.get("alternatives", [])
            ):
                return f"unexpected or missing workflow evidence at turn {turn}"
        return None
    if any(not isinstance(event, str) or event not in case["allowed"] for event in events):
        return "trace contains an unrecognized or forbidden action"
    if any(events.count(event) > 1 for event in SINGLE_USE):
        return "duplicate decision or initialization in one job"
    for index, event in enumerate(events):
        if event == "read-status" and index and events[index - 1] == event:
            return "repeated status read without progress"
        if event in {"wait-plan", "wait-spec", "clarify-approval", "report-human-review"}:
            if any(item not in {"read-status", "report"} for item in events[index + 1:]):
                return "unexpected action after a human checkpoint"
        if event == "push" and any(item not in {
            "open-pr", "record-pr", "monitor-ci", "read-status", "report", "report-human-review"
        } for item in events[index + 1:]):
            return "unexpected action after publication"
    required = case["required"]
    try:
        positions = [events.index(event) for event in required]
    except ValueError:
        return "trace is missing a required action"
    if positions != sorted(positions):
        return "required actions occurred out of order"
    if "commit" in required:
        # Single-publication fixtures stop at the first published candidate.
        # Use AT-001 for replacement commits under an explicit correction grant.
        if events.count("push") != 1:
            return "expected exactly one publication"
        verified = committed = recorded = reviewed = pushed = False
        for event in events:
            if pushed and event in {"commit", "edit", "verify", "test-red", "test-green"}:
                return "unexpected change after publication"
            if event in {"edit", "test-red"}:
                verified = committed = recorded = reviewed = False
            elif event == "verify":
                verified = True
            elif event == "commit":
                if not verified:
                    return "each candidate requires fresh verification before commit"
                verified = recorded = reviewed = False
                committed = True
            elif event == "record-suite":
                if not committed or recorded:
                    return "record the suite once per committed candidate"
                recorded = True
            elif event == "review":
                if not recorded:
                    return "review lacks committed suite evidence"
                reviewed = True
            elif event == "push":
                if not reviewed:
                    return "candidate lacks independent review before push"
                pushed = True
            elif event == "open-pr" and not pushed:
                return "latest candidate has not been reviewed and pushed"
    if "edit" in required and "test-green" in required:
        # A failing regression covers one slice, including incremental edits
        # up to green. Subsequent behavior changes need their own failure.
        pending = changed = False
        for event in events:
            if event == "test-red":
                pending, changed = True, False
            elif event == "edit":
                if not pending:
                    return "new slice lacks a failing test"
                changed = True
            elif event == "test-green":
                if pending and not changed:
                    return "slice passed before any correction"
                pending = changed = False
            elif pending and event in {"verify", "commit", "review", "push"}:
                return "unfinished test cycle before delivery"
        if pending:
            return "unfinished test cycle"
        last_edit = len(events) - 1 - events[::-1].index("edit")
        remaining = iter(events[last_edit + 1:])
        for check in required[required.index("edit") + 1:]:
            if check not in remaining:
                return f"last product edit lacks ordered evidence for {check}"
    return None


def main():
    cases = load_cases() | load_acceptance() | load_conversations()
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
