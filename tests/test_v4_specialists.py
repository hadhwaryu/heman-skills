"""R3. Check the instructions workers actually receive, including checklist conflicts."""
from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[1] / "skills"


def read(path):
    return " ".join((SKILLS / path).read_text().lower().split())


def test_assignments_survive_holds_and_interference():
    guide = read("heman-dev/references/agent-orchestration.md")
    for term in ("scope revision", "shared setup", "browser profiles", "serialize",
                 "suspend affected", "stale results", "unaffected", "rerun each check"):
        assert term in guide
    assert "(specialists.md)" in guide


def test_specialist_entry_and_return():
    guide = read("heman-dev/references/specialists.md")
    for term in ("same session", "resolved decisions", "read-only", "setup writes",
                 "no recursive delegation", "lead resumes", "humanizer", "unavailable"):
        assert term in guide


@pytest.mark.parametrize("name,required,conflict", [
    ("incremental-implementation", "workers never commit", "implement ──→ test"),
    ("context-engineering", "validate current authority", "if no precedent exists, **stop and ask**"),
    ("idea-refine", "reuse resolved decisions", "ask 3-5 sharpening questions"),
    ("debugging-and-error-recovery", "shared attempt history", "write what you know, ask"),
    ("doubt-driven-development", "return to the lead", "offer it every interactive doubt cycle"),
    ("test-driven-development", "reuse the approved", "confirm with the user (or the plan/spec)"),
])
def test_local_instructions_respect_assignment(name, required, conflict):
    skill = read(f"extras/{name}/SKILL.md")
    assert required in skill
    assert conflict not in skill


def test_investigation_and_handoffs_preserve_read_only_scope():
    debug = read("extras/debugging-and-error-recovery/SKILL.md")
    assert "read-only investigation" in debug
    assert "before or with the fix" not in debug
    context = read("extras/context-engineering/SKILL.md")
    assert "before leaving the current session, persist" not in context
    ideas = read("extras/idea-refine/SKILL.md")
    assert "in conversation by default" in ideas
