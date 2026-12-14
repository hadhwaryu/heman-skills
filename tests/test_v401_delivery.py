"""Cross-path regressions using local Git and a mock GitHub command."""
import json
import os
import re
from pathlib import Path

import pytest

from test_delivery_authorization import journal
from test_v3_workspace import CLI, call, git, repo


def test_specialist_no_direct_commit_instructions():
    offenders = []
    for skill in CLI.parents[2].glob("*/*/SKILL.md"):
        for line in skill.read_text().splitlines():
            if re.search(r"(?i)(?:^|[.*] |, |\*\* )commit (the policy|with the|your changes)|git (push|commit|reset)\b", line):
                offenders.append((skill.parent.name, line))
    assert offenders == []


@pytest.fixture
def job(repo, monkeypatch, tmp_path):
    git(repo, "remote", "add", "origin", "https://github.com/example/project.git")
    state = call(repo, "start", "hotfix", "repair", "--base", "trunk", "--scope", "README",
                 "--operation", "publish", "--operation", "remediate")
    base = state["base_commit"]
    work = Path(state["workspace"])
    (work / "README.md").write_text("old")
    git(work, "add", "README.md")
    identity = ("-c", "user.name=Test", "-c", "user.email=test@example.org")
    git(work, *identity, "commit", "-m", "original")
    head = git(work, "rev-parse", "HEAD")
    state.update(phase="shipped", pr=dict(repository="example/project", number=8, head=head))
    journal(state).write_text(json.dumps(state))
    (work / "README.md").write_text("fix")
    git(work, *identity, "commit", "-am", "fix")
    fix = git(work, "rev-parse", "HEAD")
    gh = tmp_path / "gh"
    gh.write_text('#!/bin/sh\nprintf "%s" "$PR"\n')
    gh.chmod(0o700)
    monkeypatch.setenv("PATH", str(tmp_path) + os.pathsep + os.environ["PATH"])
    return state["id"], base, head, fix


def test_shared_budget_lead_then_operator(repo, job):
    sid, base, head, fix = job
    for n in range(3):
        call(repo, "coordinate", sid, "1", "retry", "issue", f"try{n}")
    assert "budget" in call(repo, "reserve-repair", sid, base, head, fix, "0", success=False)


def test_operator_recovery_and_lead_share_budget(repo, job, monkeypatch):
    sid, base, head, fix = job
    record = call(repo, "reserve-repair", sid, base, head, fix, "2")
    assert record["coordination"]["limits"]["pr"] == 3
    call(repo, "transition", sid, "build", success=False)
    pr = dict(number=8, state="OPEN", baseRefName="trunk", baseRefOid=base,
              headRefName="fix/repair", headRefOid=fix, isCrossRepository=False)
    for override in (dict(headRefOid=head), dict(baseRefOid=head), dict(number=3)):
        monkeypatch.setenv("PR", json.dumps(pr | override))
        call(repo, "recover-repair", sid, fix, success=False)
        assert call(repo, "status", sid)["pr"]["head"] == head
    monkeypatch.setenv("PR", json.dumps(pr))
    for _ in range(2):
        recovered = call(repo, "recover-repair", sid, fix)
        assert recovered["pr"]["head"] == fix and not recovered.get("pending_repair")
    assert call(repo, "next", sid)["next"] == "monitor-pr"
    assert "budget" in call(repo, "coordinate", sid, "1", "retry", "other", "try", success=False)


def test_reject_unbound_operator_repair(repo, job):
    sid, base, head, fix = job
    for args in [(base, base, fix, "0"), (base, head, head, "0"),
                 (base, head, fix, "-1"), (base, head, fix, "3")]:
        call(repo, "reserve-repair", sid, *args, success=False)
    assert "pending_repair" not in call(repo, "status", sid)


def test_adapter_requires_both_reservations(tmp_path, monkeypatch):
    from automation import github_remediation as adapter
    from automation.review_loop import Submission
    import argparse

    candidate = Submission("example/project", 8, "a"*40, "b"*40, 7)
    args = argparse.Namespace(session="s", fix="c"*40, defect="readme")
    actions = []

    def invoke(workspace, command, sid, *params):
        actions.append((command, sid, *params))
        return {"coordination": {"limits": {"pr": 2}}}

    monkeypatch.setattr(adapter, "session_command", invoke)
    assert adapter.reserve_repair(tmp_path, args, candidate, 1, True) == 2
    assert actions == [("reserve-repair", "s", candidate.base, candidate.head, args.fix, "0", "--defect", "readme", "--review")]
    assert adapter.reserve_repair(tmp_path, args, candidate, None, False) is None
    assert len(actions) == 1


def test_failed_push_cancellation_requires_verified_old_head(repo, job, monkeypatch):
    sid, base, head, fix = job
    call(repo, "reserve-repair", sid, base, head, fix, "0")
    assert call(repo, "next", sid)["next"] == "recover-repair"
    pr = dict(number=8, state="OPEN", baseRefName="trunk", baseRefOid=base,
              headRefName="fix/repair", headRefOid=fix, isCrossRepository=False)
    monkeypatch.setenv("PR", json.dumps(pr))
    call(repo, "cancel-repair", sid, fix, success=False)
    monkeypatch.setenv("PR", json.dumps(pr | {"headRefOid": head}))
    state = call(repo, "cancel-repair", sid, fix)
    assert state["pr"]["head"] == head and "pending_repair" not in state
    assert state["coordination"]["limits"]["pr"] == 1


@pytest.mark.parametrize("spent", [2, 3])
def test_live_adapter_entry_point_against_local_session(repo, job, tmp_path, monkeypatch, spent):
    """Drive the real operator loop through mocked transport without touching GitHub."""
    import sys
    from dataclasses import replace
    from automation import github_remediation as adapter, github_review
    from automation.review_loop import Submission, CheckEvidence, ReviewEvidence

    sid, base, head, fix = job
    for n in range(spent):
        call(repo, "coordinate", sid, "1", "retry", "lead", f"try{n}")
    workspace = call(repo, "status", sid)["workspace"]
    original = Submission("example/project", 8, head, base, 1)

    class Provider:
        current = original

        def current_submission(self):
            return self.current

        def check(self, candidate):
            return CheckEvidence(candidate, "failed" if candidate == original else "passed")

        def review(self, candidate):
            return ReviewEvidence(candidate, 7, "approved")

    provider = Provider()
    monkeypatch.setattr(github_review, "GitHubReview", lambda *a, **kw: provider)
    monkeypatch.setattr(adapter, "low_risk_submission", lambda *a: True)
    publish = adapter.publish_fix

    def fake_push(path, action, *args):
        assert action == "push" and args[-1] == f"{fix}:refs/heads/fix/repair"
        provider.current = replace(original, head=fix)
        monkeypatch.setenv("PR", json.dumps(dict(number=8, state="OPEN", baseRefName="trunk",
                               baseRefOid=base, headRefName="fix/repair", headRefOid=fix,
                               isCrossRepository=False)))

    monkeypatch.setattr(adapter, "publish_fix", lambda *a: publish(*a, run_git=fake_push))
    monkeypatch.setattr(sys, "argv", ["operator", "example/project", "8", "trunk", "fix/repair",
                        "ci.yml", "7", "--fix", fix, "--session", sid, "--workspace", workspace,
                        "--defect", "lead", "--budget", str(tmp_path / "budget.db"), "--reviewed-repair",
                        f"example/project:8:trunk:{base}:{head}:{fix}"])
    assert adapter.main() == (0 if spent == 2 else 1)
    result = call(repo, "status", sid)
    assert result["pr"]["head"] == provider.current.head == (fix if spent == 2 else head)
    assert result["coordination"]["limits"]["pr"] == 3
    assert "pending_repair" not in result


def test_review_and_defect_budget_follow_operator(repo, job):
    sid, base, head, fix = job
    for i in range(3):
        call(repo, "coordinate", sid, "1", "retry", "layout", f"style{i}", "review")
    # Model prior corrections before PR creation.
    state = call(repo, "status", sid)
    state["coordination"]["limits"]["pr"] = 0
    for attempt in state["coordination"]["attempts"]["layout"]:
        attempt["budgets"] = ["review"]
    journal(state).write_text(json.dumps(state))
    for params in [("--defect", "layout"), ("--defect", "other", "--review")]:
        assert "budget" in call(repo, "reserve-repair", sid, base, head, fix, "0", *params, success=False)


def test_fence_old_writer_and_preserve_prior_holds(repo, job):
    sid, *_ = job
    state = call(repo, "status", sid)
    assert state["schema"] == 402
    state["schema"] = 4
    journal(state).write_text(json.dumps(state))
    call(repo, "resume", sid, success=False)
    migrated = call(repo, "migrate", sid)
    assert migrated == {**state, "schema": 402, "coordination": {
        "active": {}, "closed": {}, "attempts": {}, "checks": {},
        "limits": {"pr": 3, "review": 3},
    }}


def test_merge_before_recovery(repo, job, monkeypatch):
    from argparse import Namespace
    import sys
    monkeypatch.syspath_prepend(str(CLI.parent))
    import cleanup
    from repairs import operate
    sid, base, head, fix = job
    state = call(repo, "reserve-repair", sid, base, head, fix, "0")
    monkeypatch.setenv("PR", json.dumps(dict(number=8, state="MERGED", baseRefName="trunk",
         baseRefOid=fix, headRefName="fix/repair", headRefOid=fix, isCrossRepository=False,
         mergeCommit={"oid": "a"*40})))
    checks = []
    monkeypatch.setattr(cleanup, "verified_result", lambda *args: checks.append(args) or "b"*40)
    operate(state, Namespace(command="recover-repair", fix=fix), Path(state["workspace"]))
    assert checks == [(Path(state["workspace"]), "trunk", fix, "a"*40)]
    assert state["pr"]["head"] == fix and not state.get("pending_repair")


def test_advanced_base_requires_explicit_verified_revision(repo, job, monkeypatch):
    sid, base, head, fix = job
    call(repo, "reserve-repair", sid, base, head, fix, "0")
    monkeypatch.setenv("PR", json.dumps(dict(number=8, state="OPEN", baseRefName="trunk",
         baseRefOid="a"*40, headRefName="fix/repair", headRefOid=fix, isCrossRepository=False)))
    call(repo, "recover-repair", sid, fix, "--reviewed-base", base, success=False)
    result = call(repo, "recover-repair", sid, fix, "--reviewed-base", "a"*40)
    assert result["pr"]["head"] == fix and result["reconciled_base"] == "a"*40
