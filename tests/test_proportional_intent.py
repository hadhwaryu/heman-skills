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
