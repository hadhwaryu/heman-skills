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
