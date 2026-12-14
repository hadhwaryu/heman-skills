import json
from pathlib import Path
from time import time

import pytest

from test_v3_workspace import call, git, repo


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
    assert call(repo, "check-delivery", identifier, "publish") == grant
    current = json.loads(journal(state).read_text())
    current["phase"] = "shipped"
    for pr in (None, {"number": 7, "head": "b" * 40, "repository": "example/project"}):
        current["pr"] = pr
        journal(state).write_text(json.dumps(current))
        for operation in ("remediate", "merge-request"):
            result = call(repo, "check-delivery", identifier, operation, success=bool(pr))
            if pr:
                assert result == {**grant, "pull_request": pr}
            else:
                assert "pull request" in result
