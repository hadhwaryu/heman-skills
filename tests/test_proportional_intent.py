"""Offline routing contracts for discussion and mid-build corrections."""
from pathlib import Path
import runpy

import pytest

CORE = Path(__file__).resolve().parents[1] / "skills/heman-dev"
grader = runpy.run_path(str(CORE / "scripts/check_behavior.py"))


def test_conversation_guide_limits_optional_work():
    guide = " ".join((CORE / "references/intent.md").read_text().split())
    assert "Answer from context when it suffices" in guide
    assert "Open a reference only when it applies" in guide
    assert "reuse the approved plan" in guide
    assert "Keep all required checks" in guide


@pytest.mark.parametrize("case_id, first, second, extra", [
    ("CT-090", "answer", "answer", "isolate"),
    ("CT-091", "answer", "reuse-plan test-red edit verify", "write-plan"),
    ("CT-092", "identify-scope-change pause-affected", "answer", "edit"),
])
def test_proportional_turns(case_id, first, second, extra):
    case = grader["load_conversations"]()[case_id]
    before, after = first.split(), second.split()
    grade = grader["grade"]
    assert grade(case, [before, after]) is None
    assert grade(case, [before + [extra], after])
    assert grade(case, [before, [extra] + after])
    assert grade(case, [before, after[:-1]])


@pytest.mark.parametrize("number, first, second, forbidden", [
    (101, "ask-outcome", "recommend", "isolate"),
    (102, "isolate test-red edit test-green run-suite local-complete", "status", "run-suite"),
    (103, "reuse-plan inspect discover-permissions pause-affected", "answer", "edit"),
])
def test_minimal_work_per_turn(number, first, second, forbidden):
    case = grader["load_conversations"]()[f"CT-{number}"]
    events = [first.split(), second.split()]
    assert grader["grade"](case, events) is None
    for turn in range(2):
        extra = [row.copy() for row in events]
        extra[turn].append(forbidden)
        assert grader["grade"](case, extra)
    assert grader["grade"](case, [events[0][:-1], events[1]])


def test_workflow_distinguishes_focused_checks_from_delivery():
    guide = " ".join((CORE / "references/workflow.md").read_text().split())
    assert "one full suite per stable candidate" in guide
    assert "focused check passed" in guide
    assert "changed requirements" in guide
