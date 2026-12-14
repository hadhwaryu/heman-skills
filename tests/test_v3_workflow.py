from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "skills/heman-dev"


def test_portable_workflow_contract():
    text = (CORE / "SKILL.md").read_text()
    for command in ("chat", "hotfix", "feature", "update", "cleanup", "review",
                    "audit", "specs approved", "plan approved", "let's build",
                    "ship", "merge", "status", "resume", "abort", "sync main"):
        assert f"`{command}`" in text
    assert '  version: "3.1.0"' in text.splitlines()
    assert "# Heman Dev 3.1.0" in text.splitlines()
    assert "session.py" in text
    assert ".cursor/work.md" not in text
    assert "<span" not in text


def test_ship_and_spec_delegate_gates_to_core():
    for name in ("ship", "spec"):
        text = (CORE / f"references/{name}.md").read_text()
        assert "heman-dev" in text
        assert ".cursor/work.md" not in text
        assert "<span" not in text


def test_portable_skill_preserves_testing_and_security_floors():
    text = (CORE / "SKILL.md").read_text()
    for rule in (
        "Never delete, skip, or weaken tests",
        "Never expose secrets",
        "Validate untrusted inputs",
        "Bound network timeouts and retries",
        "Ask before changing hooks, CI, or security configuration",
    ):
        assert rule in text


def test_progress_updates_explain_impact_and_track_real_milestones():
    text = (CORE / "SKILL.md").read_text()
    section = text.split("## Progress updates\n", 1)[1].split("\n## ", 1)[0]
    guidance = " ".join(section.split())
    for phrase in (
        "plain language", "what you're doing and why", "result and next step",
        "failed check", "what can continue", "blocked only when",
        "milestone checklist", "only when the total is known",
        "Skip routine tool calls", "**Heman Dev · Verify**",
    ):
        assert phrase in guidance


def test_silent_skill_freshness_contract():
    text = (CORE / "SKILL.md").read_text()
    section = text.split("## Silent freshness", 1)[1].split("\n## ", 1)[0]
    for rule in (
        "each repository turn", "sha-256", "before using a specialist",
        "missing or changed", "once per turn", "no network",
        "preserve the task", "never expand approval", "unreadable",
    ):
        assert rule in " ".join(section.lower().split())


def test_freshness_tracks_selected_skill_and_referenced_guidance():
    for path, marker in (
        (CORE / "SKILL.md", "## Silent freshness"),
        (ROOT / "README.md", "For automatic checks"),
    ):
        section = path.read_text().split(marker, 1)[1].split("\n## ", 1)[0]
        instructions = " ".join(section.replace("\n> ", " ").lower().split())
        assert "selected by the host" in instructions
        assert "path and digest" in instructions
        assert "referenced guidance" in instructions
        assert "even if skill.md is unchanged" in instructions
        assert "~/.agents/skills/heman-dev" not in instructions
