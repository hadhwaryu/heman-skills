"""R2. Exercise the actual workflow CLI in isolated local repositories."""
import json
from pathlib import Path

import pytest

from test_delivery_authorization import journal
from test_v3_workspace import call, git, repo, verify_suite


def job(repo):
    git(repo, "remote", "add", "origin", "https://github.com/example/project.git")
    return call(repo, "start", "hotfix", "filters", "--base", "trunk",
                "--scope", "Fix filters", "--operation", "publish", "--eligible-merge")


def decide(repo, state, action, *args, success=True):
    return call(repo, "decide", state["id"], action, "--revision", str(state["revision"]),
                "--reason", "User instruction", *args, success=success)


def test_hold_blocks_resume_transition_and_cleanup_and_preserves_grant(repo):
    state = job(repo)
    sid = state["id"]
    call(repo, "transition", sid, "verify")
    paused = decide(repo, state, "hold")
    assert paused["revision"] == 2 and paused["held"]
    for command, args in [("resume", []), ("transition", ["build"]), ("cleanup", []),
                          ("check-delivery", ["publish"])]:
        assert "hold" in call(repo, command, sid, *args, success=False)
    assert call(repo, "next", sid)["next"] == "held"
    assert "revision" in decide(repo, state, "release", success=False)
    released = decide(repo, paused, "release")
    assert released["decisions"][-1]["action"] == "release"
    verify_suite(repo, sid)
    assert call(repo, "check-delivery", sid, "publish") == state["delivery_authorization"]


def test_restrict_during_ci_survives_resume(repo):
    state = job(repo)
    sid = state["id"]
    state.update(phase="shipped", pr=dict(number=3, head=state["base_commit"], repository="example/project"))
    journal(state).write_text(json.dumps(state))
    restricted = decide(repo, state, "restrict", "--operation", "merge-request")
    assert restricted["delivery_authorization"] == state["delivery_authorization"]
    call(repo, "resume", sid)
    assert call(repo, "next", sid)["next"] == "monitor-pr"
    assert "restricted" in call(repo, "check-delivery", sid, "merge-request", success=False)


def test_narrow_and_bad_inputs(repo):
    state = job(repo)
    sid = state["id"]
    for action, args in [("release", []), ("restrict", []), ("narrow", ["--reason", " "]),
                         ("note", ["--reason", "x"*1001]), ("hold", ["--operation", "publish"])]:
        decide(repo, state, action, *args, success=False)
    narrow = decide(repo, state, "narrow")
    assert narrow["revision"] == 2
    call(repo, "transition", sid, "verify")
    call(repo, "check-delivery", sid, "publish", success=False)


def test_v3_migration_interrupted_and_legacy_writer_excluded(repo):
    state = job(repo)
    sid = state["id"]
    path = journal(state)
    lock = path.with_name("lock")
    assert lock.is_file()
    for key in ("schema", "held", "revision", "decisions"):
        del state[key]
    path.write_text(json.dumps(state))
    lock.unlink()
    lock.mkdir()
    call(repo, "migrate", sid, success=False)
    lock.rmdir()
    assert call(repo, "status", sid) == state and not lock.exists()
    migrated = call(repo, "migrate", sid)
    path.write_text(json.dumps(state))  # interruption after fencing old writers
    assert call(repo, "migrate", sid) == migrated
    assert migrated["schema"] == 403
    assert state["delivery_authorization"] == migrated["delivery_authorization"]
    with pytest.raises(FileExistsError):
        lock.mkdir()  # v3 acquires this directory before every write


def test_unknown_schema_or_removed_hold_fails_closed(repo):
    state = job(repo)
    paused = decide(repo, state, "hold")
    for broken in ({**paused, "schema": 5}, {**paused, "held": False}, {**paused, "decisions": []}):
        journal(state).write_text(json.dumps(broken))
        assert call(repo, "status", state["id"]) == broken
        call(repo, "resume", state["id"], success=False)
        assert json.loads(journal(state).read_text()) == broken


def test_manual_attachment_is_preserved(repo):
    host = repo.parent / "manual"
    git(repo, "worktree", "add", "--detach", str(host))
    state = call(host, "start", "update", "screen", "--host-workspace", "--manual-attachment")
    assert state["attachment"] == "manual" and state["ownership"] == "host"
    call(repo, "abort", state["id"], success=False)
    assert Path(state["workspace"]).exists()


def test_blocked_merged_cleanup_not_retried_automatically(repo, monkeypatch):
    from test_v3_workspace import CLI
    monkeypatch.syspath_prepend(str(CLI.parent))
    import session
    import cleanup

    state = job(repo)
    state.update(phase="shipped", pr=dict(number=3, head=state["base_commit"], repository="example/project"))
    path = journal(state)
    path.write_text(json.dumps(state))
    (Path(state["workspace"]) / "user-work").write_text("preserve")
    monkeypatch.setattr(cleanup, "github_pr", lambda *args: dict(
        merged=True, head=state["base_commit"], branch=state["branch"]))
    assert session.reconcile(path.parent.parent, repo)[state["id"]] == "blocked"
    assert json.loads(path.read_text())["cleanup_blocked"]
    monkeypatch.setattr(cleanup, "github_pr", lambda *a: pytest.fail("duplicate cleanup"))
    assert session.reconcile(path.parent.parent, repo)[state["id"]] == "blocked"


def test_abort_cannot_retire_workspace_during_assignment(repo):
    state = job(repo)
    sid = state["id"]
    call(repo, "coordinate", sid, "1", "assign", "mobile", "filters")
    assert "active" in call(repo, "abort", sid, success=False)
    assert Path(state["workspace"]).exists()


def test_provisioning_cannot_overwrite_accepted_hold(repo, monkeypatch):
    import argparse
    from test_v3_workspace import CLI
    monkeypatch.syspath_prepend(str(CLI.parent))
    import session

    real_git = session.git
    root = repo / ".git/heman-dev"

    def intercept(path, *args, **kwargs):
        if args[:2] == ("worktree", "add"):
            pending, = call(repo, "list")
            assert "locked" in decide(repo, pending, "hold", success=False)
        return real_git(path, *args, **kwargs)

    monkeypatch.setattr(session, "git", intercept)
    args = argparse.Namespace(lane="hotfix", slug="provision", scope=None, hours=None,
                              operation=[], eligible_merge=False, base="trunk",
                              host_workspace=False, manual_attachment=False)
    started = session.start(repo, root, args)
    assert decide(repo, started, "hold")["held"]


def test_restrict_remediation_prevents_replacement_publication(repo):
    git(repo, "remote", "add", "origin", "https://github.com/example/project.git")
    state = call(repo, "start", "hotfix", "filters", "--base", "trunk", "--scope", "filters",
                 "--operation", "publish", "--operation", "remediate")
    sid = state["id"]
    state.update(phase="shipped", pr=dict(number=3, head=state["base_commit"], repository="example/project"))
    journal(state).write_text(json.dumps(state))
    call(repo, "check-delivery", sid, "remediate")
    call(repo, "transition", sid, "build")
    decide(repo, state, "restrict", "--operation", "remediate")
    call(repo, "transition", sid, "verify")
    assert "replacement" in call(repo, "check-delivery", sid, "publish", success=False)
    assert call(repo, "next", sid)["next"] == "check-direct-instructions"
