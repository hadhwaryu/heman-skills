"""Efficiency regressions for single-job and two-turn workflow observations."""
from pathlib import Path
import runpy

import pytest

grader = runpy.run_path(str(Path(__file__).resolve().parents[1] / "skills/heman-dev/scripts/check_behavior.py"))
grade = grader["grade"]
cases = grader["load_cases"]()
conversations = grader["load_conversations"]()


@pytest.mark.parametrize("count", [2, 128])
def test_unchanged_status_does_not_loop(count):
    assert grade(cases["status"], ["read-status"] * count)
    assert grade(cases["status"], ["read-status"]) is None
    assert grade(conversations["CT-053"], [["pending"], ["pending"]]) is None


def test_advice_can_omit_offer_without_losing_recommendation():
    case = conversations["CT-002"]
    for first in (["recommend"], ["recommend", "offer"]):
        assert grade(case, [first, ["estimate"]]) is None
    for first in ([], ["offer"], ["recommend", "offer", "offer"], ["recommend", "edit"]):
        assert grade(case, [first, ["estimate"]])
    assert grade(case, [["recommend"], ["offer", "estimate"]])


def test_parallel_finishes_can_race_only_after_note():
    case = conversations["CT-029"]
    assignments = ["assign-desktop", "assign-mobile"]
    assert grade(case, [assignments, ["note", "finish-mobile", "finish-desktop"]]) is None
    for second in (["finish-mobile", "note", "finish-desktop"],
                   ["note", "finish-mobile", "finish-mobile"],
                   ["note", "finish-mobile"], ["note", "finish-mobile", "finish-desktop", "push"]):
        assert grade(case, [assignments, second])


def test_small_local_typo_stays_serial_without_prompt():
    case = conversations["CT-081"]
    first = ["update", "isolate", "plan", "serial", "edit", "verify"]
    assert grade(case, [first, ["status"]]) is None
    for extra in ("launch-worker", "wait-plan", "write-spec", "publish"):
        assert grade(case, [first[:3] + [extra] + first[3:], ["status"]])


def test_slow_investigation_reassesses_before_user_followup():
    case = conversations["CT-082"]
    first = ["investigate", "reassess", "assign-read-pair", "report-assignments"]
    assert grade(case, [first, ["summarize"]]) is None
    assert grade(case, [first[:1], first[1:] + ["summarize"]])
    assert grade(case, [first[:1] + first[2:], ["summarize"]])
    assert grade(case, [first + ["edit"], ["summarize"]])


def test_idle_assignment_requires_confirmation_before_transfer():
    case = conversations["CT-083"]
    first = ["inspect-worker", "request-progress", "continue-independent"]
    second = ["confirm-stopped", "preserve-partial", "stop-worker", "reassign"]
    assert grade(case, [first, second]) is None
    assert grade(case, [first + ["stop-worker"], second])
    assert grade(case, [first, second[1:]])
