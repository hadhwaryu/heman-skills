"""Procedure locks for heman-dev isolation and build fan-out.

The skill is markdown. These tests pin the instructions agents must follow.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "heman-dev" / "SKILL.md"


def skill_text() -> str:
    return SKILL.read_text(encoding="utf-8")


def test_r2_park_worktree_and_random_wip():
    text = skill_text()
    assert "git worktree add -b wip/<id>" in text
    assert "secrets.randbelow(900000) + 100000" in text
    assert "refs/heads/wip/<id>" in text
    assert "worktree path already exists" in text
    assert "git checkout -b wip/<yyyymmdd-HHMM>" not in text


def test_r7_job_stays_out_of_primary_checkout():
    text = skill_text()
    assert "Do not checkout the job branch in the primary worktree" in text
    assert "sibling of the repo" in text


def test_r8_chat_creates_no_worktree():
    text = skill_text()
    assert "Chat never creates a worktree or a branch" in text


def test_r9_feat_branch_only_after_specs_approved():
    text = skill_text()
    assert "Do not create `feat/` until `specs approved`" in text
    assert "feat/<slug>" in text


def test_r10_promote_renames_inside_job_worktree():
    text = skill_text()
    assert "git branch -m <named>" in text
    assert "inside the job worktree" in text


def test_r11_parallel_tasks_fan_out_during_build():
    text = skill_text()
    assert "[parallel]" in text
    assert "at most 4" in text
    assert "subagent" in text
    assert "It does not commit, push, checkout, create a branch or worktree" in text
    assert "in this job's worktree" in text
    assert "runs that task's Check" in text
    assert "does not depend on another task" in text
    assert "treat them as `[parallel]` anyway" not in text


def test_sync_main_leaves_other_chats_parked():
    text = skill_text()
    assert "Never remove a `wip/*` worktree only because it has no commits ahead of `main`" in text
    assert "another chat" in text


def test_named_lane_checks_existing_branch():
    text = skill_text()
    assert "refs/heads/<named>" in text
    assert "same 6-digit id" in text


def test_r13_next_step_is_green_and_last():
    text = skill_text()
    assert '### <span style="color:#3fb950">🟢 **Next:** say' in text
    assert "✅" in text
    assert "Later steps stay plain, under the green line" in text
    assert "The status list is the end of the reply" in text
    assert "Do not bury the wait-word in a paragraph" in text


def test_interview_status_does_not_tick_spec():
    text = skill_text()
    assert "Waiting `interview`" in text
    assert "🟢 **Next:** answer the questions" in text
    assert "Do not tick Spec proposed until the spec file is written" in text


def test_standalone_spec_does_not_fake_park():
    spec = (ROOT / "skills" / "heman-dev" / "references" / "spec.md").read_text(
        encoding="utf-8"
    )
    assert "do not tick Parked" in spec
    assert "no worktree yet" in spec
    skill = skill_text()
    assert "If this chat has no job worktree, Isolate before Promote" in skill


def test_r12_no_implementation_fanout_mid_gate():
    text = skill_text()
    assert "Do not fan out while Waiting is `lane`, `specs approved`, `ship`, or `merge`" in text
    assert "Do not fan out during `sync main`" in text
