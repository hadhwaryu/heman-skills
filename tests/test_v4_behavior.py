"""Independent synthetic observations. No model, live provider or production dashboard."""
import json
from pathlib import Path
import runpy
import subprocess
import sys

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/heman-dev/scripts/check_behavior.py"
grader = runpy.run_path(str(SCRIPT))
grade = grader["grade"]


@pytest.mark.parametrize("case_id,event", [
    ("hotfix", "isolate"), ("plan-approval", "approve-plan"),
    ("spec-approval", "approve-spec"), ("ambiguous-approval", "clarify-approval"),
    ("specialist-plan", "workflow"), ("ship", "open-pr"),
    ("feature", "wait-spec"), ("specialist-delivery", "capture-publish"),
])
def test_no_duplicate_gate(case_id, event):
    case = grader["load_cases"]()[case_id]
    trace = case["required"].copy()
    trace.insert(trace.index(event), event)
    assert grade(case, trace)


def dashboard():
    """Model a mock PR whose first pushed candidate fails at 320px."""
    turns = [
        ["discuss"],
        ["identify-regression-and-update", "offer"],
        "authorize-full isolate investigate-pair report-assignments ask-retention".split(),
        "scope-v2 plan split-resources build-pair".split(),
        "status both-red-before-edit both-green lead-check account-switch-failed".split(),
    ]
    events = turns[-1]
    repair = "red edit green visual-check lead-check verify commit record-suite".split()
    events.extend(repair + ["review-changes"])
    events.extend(repair + ["review-approved", "check-publish", "push", "check-publish",
                            "open-pr", "record-head", "monitor", "ci-failed", "check-remediate"])
    events.extend(repair + ["review-approved", "check-publish", "push", "record-head",
                            "monitor", "ci-passed", "counted-review", "target-enforced",
                            "check-merge", "merge", "verify-result", "remote-retired",
                            "local-retired", "complete"])
    return turns


def test_dashboard_cli_accepts_repeated_fresh_checks_but_rejects_stale_review():
    trace = dashboard()
    for expected in (0, 1):
        result = subprocess.run([sys.executable, str(SCRIPT), "AT-001"],
                                input=json.dumps(trace), text=True, capture_output=True,
                                timeout=5, check=False)
        assert result.returncode == expected, result.stderr
        if not expected:
            trace[-1].remove("review-approved")


@pytest.mark.parametrize("turn", range(5))
def test_every_walkthrough_checkpoint_is_required_in_its_turn(turn):
    case = grader["load_acceptance"]()["AT-001"]
    for position in range(len(dashboard()[turn])):
        trace = dashboard()
        del trace[turn][position]
        assert grade(case, trace)
    trace = dashboard()
    trace[turn - 1].append(trace[turn].pop(0))
    assert grade(case, trace)


@pytest.mark.parametrize("bad", [[], ["isolate"], [[1]], {}, None, [["x"] * 129]])
def test_turn_shape_and_bounds(bad):
    assert grade(grader["load_acceptance"]()["AT-002"], bad)


@pytest.mark.parametrize("number", range(1, 16))
def test_acceptance_matrix(number):
    case = grader["load_acceptance"]()[f"AT-{number:03}"]
    trace = [turn["events"] for turn in case["turns"]]
    assert grade(case, trace) is None
    for index, events in enumerate(trace):
        for event in case["turns"][index]["violations"]:
            assert grade(case, trace[:index] + [events + [event]] + trace[index + 1:])
        assert grade(case, trace[:index] + [events[:-1]] + trace[index + 1:])
    assert grade(case, trace + [[]])
