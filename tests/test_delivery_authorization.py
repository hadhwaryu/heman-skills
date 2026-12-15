import json
from pathlib import Path
from time import time

import pytest

from test_v3_workspace import call, git, repo, record_artifact, verify_suite


def start(repo):
    git(repo, "remote", "add", "origin", "https://github.com/example/project.git")
    return call(repo, "start", "hotfix", "delivery", "--base", "trunk")


def authorize(repo, state, *args, success=True, mode="autonomous"):
    return call(repo, "authorize-delivery", state["id"], "--scope", "Fix issue 7",
                "--mode", mode, *args, success=success)


def journal(state):
    return Path(state["repo"]) / "heman-dev" / state["id"] / "state.json"


def test_authorization_survives_resume_and_only_grants_explicit_operations(repo):
    state = start(repo)
    identifier = state["id"]
    approval = authorize(repo, state, "--operation", "publish")["delivery_authorization"]
    assert call(repo, "resume", identifier)["delivery_authorization"] == approval
    call(repo, "transition", identifier, "verify")
    verify_suite(repo, identifier)
    assert call(repo, "check-delivery", identifier, "publish") == approval
    assert "operation" in call(repo, "check-delivery", identifier, "remediate", success=False)
    assert "overwritten" in authorize(repo, state, "--operation", "publish", success=False)


@pytest.mark.parametrize("mode", ["strict", "interactive"])
def test_nonautonomous_modes_cannot_grant_automatic_operations(repo, mode):
    state = start(repo)
    assert "autonomous" in authorize(repo, state, "--eligible-merge", mode=mode, success=False)


@pytest.mark.parametrize("kind", ["expiry", "legacy", "base", "origin", "inconsistent-operation"])
def test_invalid_or_changed_bindings_fail_closed(repo, kind):
    state = start(repo)
    authorized = authorize(repo, state, "--operation", "publish")
    call(repo, "transition", state["id"], "verify")
    approval = authorized["delivery_authorization"]
    if kind == "expiry":
        approval["expires_at"] = int(time()) - 1
    elif kind == "legacy":
        del approval["version"]
    elif kind == "base":
        approval["base_branch"] = "other"
    elif kind == "origin":
        git(repo, "remote", "set-url", "origin", "https://github.com/example/other.git")
    else:
        approval["operations"].append("merge-request")
    current = json.loads(journal(state).read_text())
    current["delivery_authorization"] = approval
    journal(state).write_text(json.dumps(current))
    call(repo, "check-delivery", state["id"], "publish", success=False)


def test_merge_request_requires_shipped_phase_and_matching_pr(repo):
    state = start(repo)
    state = authorize(repo, state, "--eligible-merge", "--operation", "remediate")
    identifier = state["id"]
    assert "phase" in call(repo, "check-delivery", identifier, "merge-request", success=False)
    state["phase"] = "shipped"
    state["pr"] = {"number": 7, "head": "a" * 40, "repository": "example/other"}
    journal(state).write_text(json.dumps(state))
    assert "pull request" in call(repo, "check-delivery", identifier, "merge-request", success=False)
    state["pr"]["repository"] = "example/project"
    journal(state).write_text(json.dumps(state))
    call(repo, "check-delivery", identifier, "merge-request", success=False)
    state["pr"]["head"] = git(state["workspace"], "rev-parse", "HEAD")
    journal(state).write_text(json.dumps(state))
    checked = call(repo, "check-delivery", identifier, "merge-request")
    assert checked["eligible_merge"] is True
    assert checked["pull_request"] == state["pr"]
    assert call(repo, "check-delivery", identifier, "remediate")["repository"] == "example/project"


def test_authorization_cannot_be_added_after_verification(repo):
    state = start(repo)
    call(repo, "transition", state["id"], "verify")
    call(repo, "transition", state["id"], "build")
    assert "before verification" in authorize(repo, state, "--operation", "publish", success=False)


def test_mismatched_origin_push_url_blocks_authorization(repo):
    state = start(repo)
    git(repo, "remote", "set-url", "--push", "origin", "https://github.com/example/other.git")
    assert "fetch and push" in authorize(repo, state, "--operation", "publish", success=False)


def test_documented_follow_through_grant_survives_phase_changes(repo):
    import shlex

    core = Path(__file__).resolve().parents[1] / "skills/heman-dev"
    guide = (core / "references/autonomous-delivery.md").read_text()
    example = next(line for line in guide.splitlines()
                   if line.startswith("session.py authorize-delivery "))
    state = start(repo)
    identifier = state["id"]
    _, command, session, *options = shlex.split(example)
    assert (command, session) == ("authorize-delivery", "SESSION")
    grant = call(repo, command, identifier, *options)["delivery_authorization"]
    assert grant["scope"] == "Fix issue 7"
    assert call(repo, "resume", identifier)["delivery_authorization"] == grant
    call(repo, "transition", identifier, "verify")
    verify_suite(repo, identifier)
    assert call(repo, "check-delivery", identifier, "publish") == grant
    current = json.loads(journal(state).read_text())
    current["phase"] = "shipped"
    for pr in (None, {"number": 7, "head": git(state["workspace"], "rev-parse", "HEAD"), "repository": "example/project"}):
        current["pr"] = pr
        journal(state).write_text(json.dumps(current))
        for operation in ("remediate", "merge-request"):
            result = call(repo, "check-delivery", identifier, operation, success=bool(pr))
            if pr:
                assert result == {**grant, "pull_request": pr}
            else:
                assert "pull request" in result


@pytest.mark.parametrize("lane", ["feature", "update", "cleanup", "hotfix"])
def test_start_tracks_delivery_across_lanes(repo, lane):
    git(repo, "remote", "add", "origin", "https://github.com/example/project.git")
    state = call(repo, "start", lane, "cache", "--base", "trunk",
                 "--scope", "Handle empty cache", "--operation", "publish",
                 "--operation", "remediate", "--eligible-merge")
    sid = state["id"]
    assert state["delivery_authorization"]["operations"] == ["merge-request", "publish", "remediate"]
    if lane == "feature":
        record_artifact(repo, state, "spec")
        call(repo, "approve-spec", sid, "cache")
    if lane != "hotfix":
        record_artifact(repo, state, "plan")
        call(repo, "transition", sid, "build")
        work = state["workspace"]
        git(work, "add", ".")
        git(work, "-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-m", "artifacts")
    call(repo, "transition", sid, "verify")
    verify_suite(repo, sid)
    call(repo, "resume", sid)
    assert call(repo, "next", sid)["next"] == "review-for-publication"
    current = json.loads(journal(state).read_text())
    current.update(phase="shipped", pr=dict(number=2, head=git(state["workspace"], "rev-parse", "HEAD"), repository="example/project"))
    journal(state).write_text(json.dumps(current))
    assert call(repo, "next", sid)["next"] == "monitor-and-check-merge"
    current["pr"]["head"] = "b" * 40
    journal(state).write_text(json.dumps(current))
    assert "head" in call(repo, "next", sid, success=False)


@pytest.mark.parametrize("args", [
    ("update", "cache", "--operation", "publish"),
    ("feature", "--scope", "Only scope"),
    ("review", "--scope", "Review", "--eligible-merge"),
    ("hotfix", "cache", "--scope", "Fix", "--operation", "remediate"),
    ("cleanup", "cache", "--scope", "Clean", "--eligible-merge"),
])
def test_invalid_start_delivery_leaves_no_session(repo, args):
    call(repo, "start", *args, success=False)
    assert not (repo / ".git/heman-dev").exists()


def test_next_distinguishes_local_and_publish_only(repo):
    state = start(repo)
    sid = state["id"]
    call(repo, "transition", sid, "verify")
    assert call(repo, "next", sid)["next"] == "check-direct-instructions"
    state = call(repo, "start", "hotfix", "second", "--base", "trunk",
                 "--scope", "Fix issue 2", "--operation", "publish")
    sid = state["id"]
    state.update(phase="shipped", pr=dict(number=2, head=git(state["workspace"], "rev-parse", "HEAD"), repository="example/project"))
    journal(state).write_text(json.dumps(state))
    assert call(repo, "next", sid)["next"] == "monitor-pr"
    state["delivery_authorization"]["expires_at"] = 1
    journal(state).write_text(json.dumps(state))
    assert "expired" in call(repo, "next", sid, success=False)


def test_start_rejects_mismatched_remote_before_creating_workspace(repo):
    git(repo, "remote", "add", "origin", "https://github.com/example/project.git")
    git(repo, "remote", "set-url", "--push", "origin", "https://github.com/example/other.git")
    assert "fetch and push" in call(repo, "start", "update", "cache", "--base", "trunk",
                                    "--scope", "Fix cache", "--operation", "publish", success=False)
    assert not (repo / ".git/heman-dev").exists()


def test_publication_guide_preserves_direct_requests():
    core = Path(__file__).resolve().parents[1] / "skills/heman-dev"
    text = (core / "SKILL.md").read_text()
    assert "session.py next" in text
    assert "standing instruction" in text
    assert "direct ship" in text
    assert "No publishing or merging" not in text


def test_direct_ship_after_verification_tracks_pr_without_grant(repo, monkeypatch, tmp_path):
    import os

    state = start(repo)
    sid = state["id"]
    assert call(repo, "next", sid)["next"] == "build"
    call(repo, "transition", sid, "verify")
    assert call(repo, "next", sid)["next"] == "check-direct-instructions"
    gh = tmp_path / "gh"
    pr = dict(number=4, state="OPEN", baseRefName="trunk", baseRefOid=state["base_commit"], headRefName=state["branch"],
              headRefOid=state["base_commit"], isCrossRepository=False)
    gh.write_text("#!/bin/sh\necho '" + json.dumps(pr) + "'\n")
    gh.chmod(0o700)
    monkeypatch.setenv("PATH", str(tmp_path) + os.pathsep + os.environ["PATH"])
    call(repo, "record-pr", sid, "4", success=False)
    verify_suite(repo, sid)
    call(repo, "record-pr", sid, "4")
    call(repo, "resume", sid)
    assert call(repo, "next", sid) == {"phase": "shipped", "next": "monitor-pr"}
    call(repo, "check-delivery", sid, "merge-request", success=False)
    git(repo, "remote", "set-url", "origin", "https://github.com/example/other.git")
    call(repo, "next", sid, success=False)
    git(repo, "remote", "set-url", "origin", "https://github.com/example/project.git")
    git(state["workspace"], "-c", "user.name=Test", "-c", "user.email=test@example.org",
        "commit", "--allow-empty", "-m", "different head")
    assert "head" in call(repo, "next", sid, success=False)


def test_start_preserves_requested_expiry(repo):
    git(repo, "remote", "add", "origin", "https://github.com/example/project.git")
    args = ("start", "update", "cache", "--base", "trunk", "--scope", "Fix cache",
            "--operation", "publish", "--hours")
    for hours in ("0", "169"):
        call(repo, *args, hours, success=False)
        assert not (repo / ".git/heman-dev").exists()
    grant = call(repo, *args, "1")["delivery_authorization"]
    assert grant["expires_at"] - grant["issued_at"] == 3600


@pytest.mark.parametrize("expected,actual", [
    ("merge", "publish"), ("merge", "local"), ("publish", "merge"),
    ("publish", "local"), ("local", "publish"), ("local", "merge"),
    ("local", "local"), ("publish", "publish"), ("merge", "merge"),
])
def test_start_checks_endpoint_before_creating_session(repo, expected, actual):
    git(repo, "remote", "add", "origin", "https://github.com/example/project.git")
    args = ["start", "update", "widget", "--base", "trunk", "--expect-endpoint", expected]
    if actual != "local":
        args.extend(["--scope", "Widget display", "--operation", "publish"])
    if actual == "merge":
        args.append("--eligible-merge")
    if actual != expected:
        before = git(repo, "worktree", "list", "--porcelain")
        assert "delivery endpoint mismatch" in call(repo, *args, success=False)
        assert git(repo, "worktree", "list", "--porcelain") == before
        assert not (repo / ".git/heman-dev").exists()
        return
    state = call(repo, *args)
    grant = state.get("delivery_authorization")
    if expected == "local":
        assert grant is None
    else:
        assert grant["eligible_merge"] is (expected == "merge")
        assert set(grant["operations"]) == ({"publish", "merge-request"} if expected == "merge" else {"publish"})


@pytest.mark.parametrize("expected,flags", [
    ("publish", ["--operation", "publish", "--scope", "   "]),
    ("publish", ["--operation", "publish", "--scope", "x" * 4001]),
    ("publish", ["--operation", "publish", "--scope", "Widget", "--hours", "0"]),
    ("merge", ["--operation", "publish", "--eligible-merge", "--scope", "Widget", "--hours", "169"]),
    ("local", ["--scope", "Widget", "--operation", "remediate"]),
    ("merge", ["--scope", "Widget", "--eligible-merge"]),
    ("merge", ["--scope", "Widget", "--operation", "publish"]),
])
def test_invalid_endpoint_stops_before_reconciliation(repo, monkeypatch, expected, flags):
    import sys
    from test_v3_workspace import CLI

    monkeypatch.syspath_prepend(str(CLI.parent))
    import session

    def unexpected_cleanup(*args):
        pytest.fail("attempted reconciliation before rejecting delivery flags")

    monkeypatch.setattr(session, "reconcile", unexpected_cleanup)
    monkeypatch.setattr(sys, "argv", ["session.py", "--repo", str(repo), "start", "update",
                                      "widget", "--expect-endpoint", expected, *flags])
    with pytest.raises(SystemExit) as failure:
        session.main()
    assert failure.value.code == 1
