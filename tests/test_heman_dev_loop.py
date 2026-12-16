"""Procedure contracts for v3 lanes, gates and compact status."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "skills" / "heman-dev"
SKILL = CORE / "SKILL.md"


def skill_text() -> str:
    return SKILL.read_text(encoding="utf-8")


def test_r2_park_asks_lane_no_worktree():
    assert "Ask which coding lane only when materially ambiguous" in skill_text()


def test_r7_coding_stays_in_current_checkout():
    text = skill_text()
    assert "callable worktree retirement control" in text
    assert "start from the surviving checkout without `--host-workspace`" in text
    assert "Maintain one session per job" in text


def test_r8_chat_creates_no_branch():
    assert "No state, branch, worktree, or edits" in skill_text()


def test_r9_feat_branch_only_after_specs_approved():
    assert "`specs approved` | Approve the written spec, promote its existing WIP branch to `feat/<slug>`" in skill_text()


def test_r10_promote_renames_or_creates_named_branch():
    assert "Promotion preserves commits and pending edits" in (CORE / "references/workspace.md").read_text()


def test_r11_parallel_tasks_fan_out_during_build():
    text = skill_text()
    assert "independent build slices after approval only" in text
    assert "at most four concurrently" in text
    assert "with disjoint files and no dependency between slices" in text
    assert "lead owns Git mutations and reruns each check" in text


def test_sync_main_leaves_other_chats_wip():
    assert "without switching, resetting, or deleting other sessions" in skill_text()


def test_named_lane_checks_existing_branch():
    assert "Session IDs,\nbranch slugs and workspace ownership come from the helper" in skill_text()
    assert "branch already exists" in (CORE / "scripts/session.py").read_text()


def test_r13_next_step_is_green_and_last():
    text = skill_text()
    assert "<span" not in text
    assert "Show compact status when it helps" in text
    assert "After merge and cleanup, give the PR and completion result" in text


def test_interview_status_does_not_tick_spec():
    spec = (CORE / "references/spec.md").read_text()
    assert "Mark it proposed" in spec
    assert "Show the written spec and ask for approval" in spec


def test_standalone_spec_does_not_fake_park():
    spec = (CORE / "references/spec.md").read_text()
    assert "owns the approval and branch promotion gates" in spec
    assert "After approval, mark it approved" in spec


def test_r12_no_implementation_fanout_mid_gate():
    assert "delegate independent build slices after approval only" in skill_text()
    assert "A bare “approved”, “go” or\n“continue” does not authorize" in skill_text()


def test_adaptive_delegation_is_part_of_the_default_loop():
    core = " ".join(skill_text().split())
    assert "At each phase" in core
    assert "delegate automatically" in core
    assert "(references/agent-orchestration.md)" in core


def test_orchestration_preserves_boundaries_and_reports_real_progress():
    guide = " ".join((CORE / "references/agent-orchestration.md").read_text().split())
    for rule in (
        "read-only before build approval", "host capacity", "four workers",
        "Never delegate recursively", "one writer per file", "failing test",
        "confirmed assignments", "stop the worker", "continue locally",
        "independent review remains mandatory",
    ):
        assert rule in guide


def test_direct_specialists_share_the_repository_workflow():
    text = " ".join(skill_text().split())
    for rule in (
        "including direct specialist requests", "one session and one lead",
        "impeccable", "read-only critique", "same delegation decision",
        '[ -f "$file" ] && [ -r "$file" ]',
    ):
        assert rule in text
