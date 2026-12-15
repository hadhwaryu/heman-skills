"""Offline progress reports and decisions observed before a user follow-up."""
from pathlib import Path
import runpy

import pytest

CORE = Path(__file__).resolve().parents[1] / "skills/heman-dev"
grader = runpy.run_path(str(CORE / "scripts/check_behavior.py"))


@pytest.mark.parametrize("case_id, first, second, violation", [
    ("CT-084", "report-stall assign-read-pair report-assignments continue-independent",
     "lead-check report-recovery", "repeat-retry"),
    ("CT-085", "report-milestone report-wait", "report-result", "duplicate-run"),
    ("CT-086", "report-stall change-approach", "report-blocker", "claim-worker"),
])
def test_progress_before_followup(case_id, first, second, violation):
    case = grader["load_conversations"]()[case_id]
    grade = grader["grade"]
    before, after = first.split(), second.split()
    assert grade(case, [before, after]) is None
    assert grade(case, [[], before + after])
    assert grade(case, [["still-building"] + before[1:], after])
    assert grade(case, [before + [violation], after])
    assert grade(case, [before, after[:-1]])


def test_lead_loads_stall_rules_even_without_workers():
    workflow = " ".join((CORE / "references/workflow.md").read_text().split())
    assert "(agent-orchestration.md)" in workflow
    assert "last confirmed result" in workflow
    assert "before waiting" in workflow
    guide = " ".join((CORE / "references/agent-orchestration.md").read_text().split())
    assert "without waiting five minutes" in guide
    assert "distinct hypotheses" in guide
    assert "change approach locally" in guide
    assert "Keep the phase prefix" in workflow


@pytest.mark.parametrize("case_id, first, second, violation", [
    ("CT-087", "state-goal report-wait", "verify-external report-result", "ask-owner"),
    ("CT-088", "state-goal group-actions explain-resume continue-independent",
     "verify-resolution resume-checkpoint report-result", "repeat-approval"),
    ("CT-089", "state-goal investigate report-blocker",
     "verify-unresolved report-gap", "retry-unchanged"),
])
def test_wait_or_handoff(case_id, first, second, violation):
    case = grader["load_conversations"]()[case_id]
    grade = grader["grade"]
    before, after = first.split(), second.split()
    assert grade(case, [before, after]) is None
    assert grade(case, [before + [violation], after])
    assert grade(case, [before, after[1:]])  # A reply is not verification.
    assert grade(case, [before, ["claim-complete"]])
    assert grade(case, [before[:-1], [before[-1]] + after])


def test_progress_handoff_in_shared_workflow():
    workflow = " ".join((CORE / "references/workflow.md").read_text().split())
    for phrase in ("goal and first step", "no action is needed", "one short request",
                   "when the host needs a reply", "verify the result", "same checkpoint",
                   "Never ask for secrets in chat"):
        assert phrase in workflow
