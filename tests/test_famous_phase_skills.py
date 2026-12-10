"""Famous phase skills adaptations (docs/features/famous-phase-skills.md)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
HEMAN_DEV = SKILLS / "heman-dev" / "SKILL.md"

NEW_EXTRAS = (
    "debugging-and-error-recovery",
    "test-driven-development",
    "code-simplification",
    "api-and-interface-design",
    "browser-testing-with-devtools",
    "domain-modeling",
)

NEW_SITUATIONAL = (
    "handoff",
    "prototype",
)

ORCHESTRATION_MARKERS = (
    "heman-dev",
    "do not replace",
)

GATE_OWNERSHIP_FORBIDDEN = (
    "Waiting: ship",
    "specs approved",
    "plan approved",
    "let's build",
    "owns the loop",
    "create feat/",
)


def _read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def test_new_extras_have_orchestration_banner():
    """R1: each new extra shows heman-dev orchestration banner."""
    missing = []
    for name in NEW_EXTRAS:
        path = SKILLS / "extras" / name / "SKILL.md"
        assert path.is_file(), f"missing {path.relative_to(ROOT)}"
        text = path.read_text(encoding="utf-8").lower()
        if not all(m.lower() in text for m in ORCHESTRATION_MARKERS):
            missing.append(name)
    assert not missing, f"extras missing orchestration banner: {missing}"


def test_new_skills_have_attribution():
    """R4: each new skill names upstream inspiration."""
    paths = [SKILLS / "extras" / n / "SKILL.md" for n in NEW_EXTRAS]
    paths += [SKILLS / "situational" / n / "SKILL.md" for n in NEW_SITUATIONAL]
    weak = []
    for path in paths:
        text = path.read_text(encoding="utf-8").lower()
        if "adapted from" not in text and "inspired by" not in text:
            weak.append(path.relative_to(ROOT).as_posix())
    assert not weak, f"skills missing attribution: {weak}"


def test_debugging_requires_feedback_loop():
    """R5: debugging skill requires tight feedback loop + regression test."""
    text = _read("skills/extras/debugging-and-error-recovery/SKILL.md").lower()
    assert "feedback loop" in text
    assert "regression" in text
    assert "hypothes" in text


def test_tdd_requires_seam_and_red_green():
    """R6: TDD skill requires agreed seam and red-green slices."""
    text = _read("skills/extras/test-driven-development/SKILL.md").lower()
    assert "seam" in text
    assert "failing test" in text or "red" in text
    assert "green" in text or "pass" in text


def test_handoff_produces_document_shape():
    """R7: handoff skill produces a document another agent can continue from."""
    text = _read("skills/situational/handoff/SKILL.md").lower()
    assert "handoff" in text
    assert "goal" in text or "status" in text
    assert "next" in text


def test_idea_refine_has_grill_mode():
    """R8: idea-refine supports relentless grill interview mode."""
    text = _read("skills/extras/idea-refine/SKILL.md").lower()
    assert "grill" in text
    assert "frontier" in text or "round" in text


def test_frontend_ui_has_react_craft():
    """R9: frontend-ui-engineering includes React production craft section."""
    text = _read("skills/extras/frontend-ui-engineering/SKILL.md").lower()
    assert "react" in text
    assert "waterfall" in text or "waterfalls" in text or "composition" in text
    assert "bundle" in text or "client component" in text or "server component" in text


def test_heman_dev_table_lists_new_extras():
    """R10: heman-dev Extra skills table points at new extras."""
    text = HEMAN_DEV.read_text(encoding="utf-8")
    missing = [n for n in NEW_EXTRAS if n not in text]
    assert not missing, f"heman-dev table missing extras: {missing}"


def test_new_skills_do_not_own_gates():
    """R11: new skills must not claim lanes / wait-words / branching ownership."""
    paths = [SKILLS / "extras" / n / "SKILL.md" for n in NEW_EXTRAS]
    paths += [SKILLS / "situational" / n / "SKILL.md" for n in NEW_SITUATIONAL]
    offenders = []
    for path in paths:
        text = path.read_text(encoding="utf-8")
        hits = [p for p in GATE_OWNERSHIP_FORBIDDEN if p in text]
        hard = [p for p in hits if p in ("Waiting: ship", "specs approved", "plan approved", "let's build", "create feat/")]
        if hard:
            offenders.append(f"{path.relative_to(ROOT)}: {hard}")
    assert not offenders, "skills claim gate ownership:\n" + "\n".join(offenders)
