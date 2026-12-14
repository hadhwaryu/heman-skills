"""Exercise 4.0.4 guidance through the actual CLI."""
from pathlib import Path

from test_delivery_authorization import journal
from test_v3_workspace import call, git, repo


def test_local_completion_tracks_current_evidence(repo):
    state = call(repo, "start", "hotfix", "local")
    sid, base = state["id"], state["base_commit"]
    work = Path(state["workspace"])
    call(repo, "transition", sid, "verify")
    assert call(repo, "next", sid)["local_status"] == "verify-candidate"
    call(repo, "coordinate", sid, "1", "verified", "suite", base, base, "fixture")
    result = call(repo, "next", sid)
    assert result["next"] == "check-direct-instructions"
    assert result["local_status"] == "verified"
    call(repo, "check-delivery", sid, "publish", success=False)
    (work / "pending").write_text("change")
    assert call(repo, "next", sid)["local_status"] == "verify-candidate"
    git(work, "add", "pending")
    git(work, "-c", "user.name=Tester", "-c", "user.email=test@example.org",
        "commit", "-m", "change")
    assert call(repo, "next", sid)["local_status"] == "verify-candidate"


def test_next_reports_workers_without_touching_progress(repo):
    state = call(repo, "start", "hotfix", "worker")
    sid = state["id"]
    call(repo, "coordinate", sid, "1", "assign", "client", "form")
    before = journal(state).read_bytes()
    result = call(repo, "next", sid)
    assert journal(state).read_bytes() == before
    assert result["next"] == "resolve-workers"
    assert result["workers"]["client"]["idle_seconds"] >= 0
    assert result["workers"]["client"]["attention"] is False
    call(repo, "coordinate", sid, "1", "progress", "client")
    call(repo, "transition", sid, "verify", success=False)
    call(repo, "coordinate", sid, "1", "finish", "client")
    assert call(repo, "next", sid) == {"phase": "build", "next": "build"}


def test_long_phase_reassessment_and_serial_fast_path():
    core = Path(__file__).resolve().parents[1] / "skills/heman-dev"
    guidance = " ".join((core / "SKILL.md").read_text().split())
    assert "five minutes" in guidance
    assert "Keep small or coupled work local" in guidance
    guide = " ".join((core / "references/agent-orchestration.md").read_text().split())
    assert "progress KEY" in guide and "confirmed termination" in guide
