"""Check the shipped instructions. Live worker selection needs host observation."""
from pathlib import Path

import pytest

GUIDE = Path(__file__).resolve().parents[1] / "skills/heman-dev/references/agent-orchestration.md"


@pytest.mark.parametrize("task,model,effort", [
    ("lookup", "economical", "low"),
    ("routine implementation", "coding", "medium"),
    ("visual verification", "vision", "medium"),
    ("critical review", "strongest", "high"),
])
def test_balanced_routes(task, model, effort):
    rows = GUIDE.read_text().lower().splitlines()
    assert any(task in row and model in row and row.endswith(f"| {effort} |") for row in rows)


def test_selection_boundaries():
    guide = " ".join(GUIDE.read_text().lower().split())
    for rule in (
        "balanced by default", "economy", "maximum", "keep small tasks local",
        "never switch the lead", "explicit authorization", "host catalog",
        "omit overrides", "untrusted", "at most once", "independent review",
        "never reset", "reasoning effort",
    ):
        assert rule in guide


@pytest.mark.parametrize("mode,preference", [
    ("Economy", "the cheapest qualified option and low effort"),
    ("Maximum", "the strongest qualified option at high effort"),
])
def test_mode_preference(mode, preference):
    guide = " ".join(GUIDE.read_text().split())
    assert f"{mode} favors {preference}" in guide
