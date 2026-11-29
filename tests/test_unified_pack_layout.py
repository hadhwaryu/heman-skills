"""Unified skills pack layout and docs (docs/features/unified-skills-pack.md)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
HEMAN_DEV = SKILLS / "heman-dev" / "SKILL.md"
README = ROOT / "README.md"
AGENTS = ROOT / "AGENTS.md"
ARCHITECTURE = ROOT / "docs" / "architecture.md"
REFERENCES = ROOT / "references"
ARCHIVE_PLAN = ROOT / "archive" / "plan-and-loop"
STUB = ROOT / "docs" / "stubs" / "heman-agent-skills-README.md"

ALLOWED_EXTRAS = {
    "idea-refine",
    "context-engineering",
    "doubt-driven-development",
    "incremental-implementation",
    "security-and-hardening",
    "frontend-ui-engineering",
    "accessibility-engineering",
    "performance-optimization",
    "heman-design",
    "debugging-and-error-recovery",
    "test-driven-development",
    "code-simplification",
    "api-and-interface-design",
    "browser-testing-with-devtools",
    "domain-modeling",
}

SITUATIONAL = {
    "architecture-review",
    "code-review",
    "exec-summary",
    "incident-rca",
    "linkedin-profile-writer",
    "meeting-followup",
    "migration-runbook",
    "star-story-bank",
    "tech-doc",
    "handoff",
    "prototype",
}

CHECKLISTS = {
    "definition-of-done.md",
    "testing-patterns.md",
    "security-checklist.md",
    "performance-checklist.md",
    "accessibility-checklist.md",
}


def _product_skill_paths() -> list[Path]:
    return sorted(SKILLS.rglob("SKILL.md"))


def test_product_skills_live_under_allowed_sections():
    """R1, R13: every SKILL.md under skills/ is in an allowed section path."""
    bad = []
    found = False
    for path in _product_skill_paths():
        found = True
        rel = path.relative_to(SKILLS).as_posix()
        parts = rel.split("/")
        if rel == "heman-dev/SKILL.md":
            continue
        if parts[0] == "extras" and len(parts) == 3 and parts[2] == "SKILL.md":
            continue
        if parts[0] == "situational" and len(parts) == 3 and parts[2] == "SKILL.md":
            continue
        if parts[0] == "human" and len(parts) == 3 and parts[2] == "SKILL.md":
            continue
        bad.append(rel)
    assert found, "expected at least one SKILL.md under skills/"
    assert not bad, "SKILL.md outside allowed sections:\n" + "\n".join(bad)


def test_no_installable_spec_or_ship_skills():
    """R4, R13: no top-level installable spec or ship skill dirs."""
    assert not (SKILLS / "spec" / "SKILL.md").is_file()
    assert not (SKILLS / "ship" / "SKILL.md").is_file()
    assert not (SKILLS / "extras" / "spec" / "SKILL.md").is_file()
    assert not (SKILLS / "extras" / "ship" / "SKILL.md").is_file()


def test_extras_under_skills_extras():
    """R8: coding extras live under skills/extras/<name>/."""
    for name in ALLOWED_EXTRAS:
        assert (SKILLS / "extras" / name / "SKILL.md").is_file(), name


def test_humanizer_under_skills_human():
    """R7 path: humanizer under skills/human/humanizer/."""
    assert (SKILLS / "human" / "humanizer" / "SKILL.md").is_file()
    assert not (SKILLS / "humanizer" / "SKILL.md").is_file()


def test_repo_root_references_checklists_remain():
    """R9: shared Craft checklists stay at repo-root references/."""
    for name in CHECKLISTS:
        assert (REFERENCES / name).is_file(), name


def test_heman_dev_embeds_spec_ship_karpathy():
    """R2: heman-dev tree includes loop plus former spec, ship, and Karpathy craft."""
    text = HEMAN_DEV.read_text(encoding="utf-8")
    refs = SKILLS / "heman-dev" / "references"
    ref_blob = ""
    if refs.is_dir():
        for p in refs.rglob("*"):
            if p.is_file():
                ref_blob += p.read_text(encoding="utf-8")
    blob = text + "\n" + ref_blob
    assert "docs/features/<" in blob or "docs/features/" in blob
    assert "Interview" in blob or "interview" in blob
    assert "pull request" in blob.lower() or "gh pr create" in blob
    assert "Think before coding" in blob
    assert "Simplicity first" in blob
    assert "Surgical Changes" in blob
    assert "Goal-driven execution" in blob


def test_install_docs_symlink_skills_not_karpathy_rules():
    """R3, R13: install docs symlink flat skills; no Karpathy rules install."""
    readme = README.read_text(encoding="utf-8")
    agents = AGENTS.read_text(encoding="utf-8")
    combined = readme + "\n" + agents
    assert "~/.cursor/skills" in combined
    assert "~/.claude/skills" in combined
    assert "karpathy-guidelines.mdc" not in combined or (
        "not" in combined.lower() and "cursor/rules" in combined
    )
    # Hard fail the old always-on install snippet.
    assert 'ln -sfn "$ROOT/rules/karpathy-guidelines.mdc"' not in readme
    assert "~/.cursor/rules/karpathy" not in agents


def test_situational_skills_present():
    """R5: absorbed custom situational skills under skills/situational/."""
    for name in SITUATIONAL:
        assert (SKILLS / "situational" / name / "SKILL.md").is_file(), name


def test_plan_and_loop_archived_not_installed():
    """R6: plan-and-loop archived, not a product skill."""
    assert (ARCHIVE_PLAN / "SKILL.md").is_file()
    assert not (SKILLS / "plan-and-loop" / "SKILL.md").is_file()
    assert not (SKILLS / "situational" / "plan-and-loop" / "SKILL.md").is_file()
    agents = AGENTS.read_text(encoding="utf-8")
    assert "plan-and-loop" in agents
    assert "heman-dev" in agents


def test_docs_describe_one_pack():
    """R10: AGENTS, README, architecture describe one pack and section model."""
    readme = README.read_text(encoding="utf-8")
    agents = AGENTS.read_text(encoding="utf-8")
    architecture = ARCHITECTURE.read_text(encoding="utf-8")
    for text in (readme, agents, architecture):
        assert "heman-dev" in text
        assert "situational" in text.lower() or "skills/situational" in text
        assert "extras" in text.lower() or "skills/extras" in text
    assert "single private pack" in readme.lower() or "one private pack" in readme.lower() or (
        "unified" in readme.lower() and "heman-agent-skills" in readme
    )
    # Sibling is retired, not an active second skills tree.
    assert "holds non-coding jobs" not in architecture
    assert "skills/spec/" not in agents or "deprecated" in agents.lower()


def test_old_feature_docs_deprecated_or_aligned():
    """R12: old separate spec/ship/karpathy-install feature docs marked deprecated."""
    for name in ("spec-skill.md", "ship-skill.md", "install-and-karpathy.md"):
        path = ROOT / "docs" / "features" / name
        text = path.read_text(encoding="utf-8")
        assert "Status: deprecated" in text or "- Status: deprecated" in text, name


def test_agent_skills_stub_readme():
    """R11: checked-in stub states the pack moved to heman-skills."""
    assert STUB.is_file()
    text = STUB.read_text(encoding="utf-8")
    assert "heman-skills" in text
    assert "moved" in text.lower()
