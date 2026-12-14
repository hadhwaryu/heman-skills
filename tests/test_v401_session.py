"""Regression cases for cross-phase handoffs in the installed session CLI."""
import json
from pathlib import Path

import pytest

from test_delivery_authorization import journal
from test_v3_workspace import call, git, repo
from test_v4_session import decide


def test_unaffected_workers_survive_note_and_partial_narrowing(repo):
    state = call(repo, "start", "hotfix", "filters")
    sid = state["id"]
    for key in ("desktop", "mobile", "backend"):
        call(repo, "coordinate", sid, "1", "assign", key, key)
    state = decide(repo, state, "note")
    call(repo, "coordinate", sid, "1", "finish", "backend")
    decide(repo, state, "narrow", "--affected", "missing", success=False)
    state = decide(repo, state, "narrow", "--affected", "mobile")
    assert state["revision"] == 3
    call(repo, "coordinate", sid, "3", "finish", "desktop")
    state = decide(repo, state, "note")
    for rev in ("1", "4"):
        call(repo, "coordinate", sid, rev, "finish", "mobile", success=False)
    call(repo, "transition", sid, "verify", success=False)
    call(repo, "coordinate", sid, "4", "stop", "mobile")
    call(repo, "transition", sid, "verify")


@pytest.mark.parametrize("change", ["hold", "narrow"])
def test_global_invalidations_survive_later_notes(repo, change):
    state = call(repo, "start", "hotfix", "filters")
    sid = state["id"]
    call(repo, "coordinate", sid, "1", "assign", "desktop", "desktop")
    state = decide(repo, state, change)
    if change == "hold":
        state = decide(repo, state, "release")
    state = decide(repo, state, "note")
    for rev in ("1", str(state["revision"])):
        call(repo, "coordinate", sid, rev, "finish", "desktop", success=False)


def test_local_only_atomically_removes_all_external_authority(repo):
    git(repo, "remote", "add", "origin", "https://github.com/example/project.git")
    state = call(repo, "start", "hotfix", "filters", "--base", "trunk", "--scope", "filters",
                 "--operation", "publish", "--operation", "remediate", "--eligible-merge")
    sid = state["id"]
    state.update(phase="shipped", pr=dict(number=3, head=state["base_commit"],
                                          repository="example/project"))
    journal(state).write_text(json.dumps(state))
    local = decide(repo, state, "local-only")
    assert local["delivery_authorization"] == state["delivery_authorization"]
    assert len(local["decisions"]) == 1
    call(repo, "resume", sid)
    assert call(repo, "next", sid)["operations"] == []
    for operation in ("remediate", "merge-request"):
        assert "restricted" in call(repo, "check-delivery", sid, operation, success=False)
    assert "local-only" in call(repo, "cleanup", sid, success=False)
    call(repo, "transition", sid, "build")
    call(repo, "transition", sid, "verify")
    assert "restricted" in call(repo, "check-delivery", sid, "publish", success=False)


@pytest.mark.parametrize("drift", ["dirty", "head", "base", "tracking"])
def test_reuse_checks_actual_workspace_and_base(repo, drift):
    if drift == "tracking":
        git(repo, "update-ref", "refs/remotes/origin/trunk", "HEAD")
        git(repo, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk")
    state = call(repo, "start", "hotfix", "filters")
    workspace = Path(state["workspace"])
    args = ["coordinate", state["id"], "1"]
    binding = ["suite", state["base_commit"], state["base_commit"], "linux"]
    call(repo, *args, "verified", *binding)
    call(repo, *args, "reuse", *binding)
    if drift == "dirty":
        (workspace / "untracked").write_text("unverified")
    else:
        git(workspace if drift == "head" else repo, "-c", "user.name=Test",
            "-c", "user.email=test@example.org", "commit", "--allow-empty", "-m", "drift")
        if drift == "tracking":
            git(repo, "update-ref", "refs/remotes/origin/trunk", "HEAD")
    for action in ("reuse", "verified"):
        assert "evidence" in call(repo, *args, action, *binding, success=False)
