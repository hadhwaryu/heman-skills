"""Drive the command immediately following a hold, migration or PR correction."""
import json
from pathlib import Path

import pytest

from test_delivery_authorization import authorize, journal, start
from test_v3_workspace import call, git, repo, verify_suite
from test_v4_session import decide
from test_v401_delivery import job

IDENTITY = ("-c", "user.name=Test", "-c", "user.email=test@example.org")


@pytest.mark.parametrize("mode", ["strict", "interactive"])
def test_manual_guidance_never_grants_automatic_operations(repo, mode):
    state = authorize(repo, start(repo), mode=mode)
    sid = state["id"]
    assert call(repo, "next", sid)["next"] == "build"
    state = call(repo, "transition", sid, "verify")
    assert call(repo, "next", sid)["next"] == "check-direct-instructions"
    call(repo, "check-delivery", sid, "publish", success=False)
    state["delivery_authorization"]["operations"] = ["publish"]
    journal(state).write_text(json.dumps(state))
    call(repo, "next", sid, success=False)
    call(repo, "check-delivery", sid, "publish", success=False)


def test_held_stop_releases_resources_without_resumption(repo):
    state = start(repo)
    sid = state["id"]
    call(repo, "coordinate", sid, "1", "assign", "ui", "form")
    paused = decide(repo, state, "hold")
    for rev, action in [("1", "stop"), ("2", "finish"), ("2", "retry")]:
        call(repo, "coordinate", sid, rev, action, "ui", success=False)
    result = call(repo, "coordinate", sid, "2", "stop", "ui")
    assert result["held"] and not result["coordination"]["active"]
    assert call(repo, "next", sid)["next"] == "held"
    call(repo, "coordinate", sid, "2", "assign", "new", "form", success=False)
    decide(repo, paused, "release")
    call(repo, "coordinate", sid, "3", "assign", "new", "form")


def provider(monkeypatch, base, head):
    monkeypatch.setenv("PR", json.dumps(dict(number=8, state="OPEN", baseRefName="trunk",
                       baseRefOid=base, headRefName="fix/repair", headRefOid=head,
                       isCrossRepository=False)))


def test_cancelled_repair_preserves_fix_and_replans(repo, job, monkeypatch):
    sid, base, head, fix = job
    call(repo, "reserve-repair", sid, base, head, fix, "0")
    provider(monkeypatch, base, head)
    state = call(repo, "cancel-repair", sid, fix)
    assert call(repo, "next", sid)["next"] == "replan-preserved-fix"
    assert git(state["workspace"], "rev-parse", "HEAD") == fix
    assert state["pr"]["head"] == head
    call(repo, "check-delivery", sid, "publish", success=False)
    call(repo, "coordinate", sid, "1", "retry", "other", "adjust")
    call(repo, "transition", sid, "build")
    git(state["workspace"], *IDENTITY, "commit", "--allow-empty", "-m", "adjust")
    call(repo, "transition", sid, "verify")
    verify_suite(repo, sid)
    call(repo, "check-delivery", sid, "publish")


def test_lead_three_replacements_cannot_publish_a_fourth(repo, job, monkeypatch):
    sid, base, head, fix = job
    work = Path(call(repo, "status", sid)["workspace"])
    for n in range(4):
        call(repo, "check-delivery", sid, "remediate", success=n < 3)
        call(repo, "coordinate", sid, "1", "retry", "defect", f"change{n}", success=n < 3)
        call(repo, "transition", sid, "build")
        git(work, *IDENTITY, "commit", "--allow-empty", "-m", f"correction {n}")
        call(repo, "transition", sid, "verify")
        verify_suite(repo, sid)
        provider(monkeypatch, base, git(work, "rev-parse", "HEAD"))
        call(repo, "check-delivery", sid, "publish", success=n < 3)
        call(repo, "record-pr", sid, "8", success=n < 3)
    assert call(repo, "next", sid)["next"] == "retry-limit"


def test_head_change_after_verify_cannot_rebind_reservation(repo, job):
    sid, *_ = job
    state = call(repo, "coordinate", sid, "1", "retry", "defect", "change")
    call(repo, "transition", sid, "build")
    git(state["workspace"], *IDENTITY, "commit", "--allow-empty", "-m", "candidate")
    call(repo, "transition", sid, "verify")
    verify_suite(repo, sid)
    call(repo, "check-delivery", sid, "publish")
    git(state["workspace"], *IDENTITY, "commit", "--allow-empty", "-m", "drift")
    call(repo, "check-delivery", sid, "publish", success=False)
    call(repo, "transition", sid, "build")
    call(repo, "transition", sid, "verify")
    call(repo, "check-delivery", sid, "publish", success=False)


@pytest.mark.parametrize("schema", [None, 4, 401])
def test_migration_never_assumes_no_attempts(repo, job, schema):
    sid, base, head, fix = job
    state = call(repo, "status", sid)
    if schema is None:
        for key in ("schema", "decisions", "held", "revision"):
            del state[key]
    else:
        state["schema"] = schema
    journal(state).write_text(json.dumps(state))
    migrated = call(repo, "migrate", sid)
    assert migrated["coordination"]["limits"] == {"pr": 3, "review": 3}
    assert call(repo, "migrate", sid) == migrated
    call(repo, "coordinate", sid, "1", "retry", "bug", "idea", success=False)
    call(repo, "reserve-repair", sid, base, head, fix, "0", success=False)


def test_migration_accounting_cannot_refund_recorded_attempts(repo, job):
    sid, *_ = job
    state = call(repo, "coordinate", sid, "1", "retry", "bug", "first", "review")
    state["schema"] = 401
    journal(state).write_text(json.dumps(state))
    for args in [("0", "0"), ("2", "4"), ("-1", "2")]:
        call(repo, "migrate", sid, "--pr-used", args[0], "--review-used", args[1], success=False)
    call(repo, "migrate", sid, "--pr-used", "2", success=False)
    migrated = call(repo, "migrate", sid, "--pr-used", "2", "--review-used", "1")
    assert migrated["coordination"]["limits"] == {"pr": 2, "review": 1}
    call(repo, "migrate", sid, "--pr-used", "0", "--review-used", "0", success=False)
    call(repo, "coordinate", sid, "1", "retry", "bug", "second")
    call(repo, "coordinate", sid, "1", "retry", "bug", "third", success=False)


def test_verify_before_commit_requires_fresh_lead_evidence(repo, job):
    sid, base, *_ = job
    state = call(repo, "coordinate", sid, "1", "retry", "defect", "change")
    call(repo, "transition", sid, "build")
    call(repo, "transition", sid, "verify")
    work = Path(state["workspace"])
    git(work, *IDENTITY, "commit", "--allow-empty", "-m", "candidate")
    head = git(work, "rev-parse", "HEAD")
    assert call(repo, "next", sid)["next"] == "bind-verified-candidate"
    call(repo, "check-delivery", sid, "publish", success=False)
    call(repo, "coordinate", sid, "1", "verified", "suite", base, head, "linux")
    call(repo, "check-delivery", sid, "publish")
    (work / "drift").write_text("dirty")
    call(repo, "check-delivery", sid, "publish", success=False)
    git(work, "add", "drift")
    git(work, *IDENTITY, "commit", "-m", "other")
    call(repo, "coordinate", sid, "1", "verified", "suite", base,
         git(work, "rev-parse", "HEAD"), "linux")
    call(repo, "check-delivery", sid, "publish", success=False)


def test_migration_rejects_attempts_disagreeing_with_counts(repo, job):
    sid, *_ = job
    state = call(repo, "coordinate", sid, "1", "retry", "bug", "first", "review")
    state["schema"] = 401
    state["coordination"]["limits"]["pr"] = 0
    journal(state).write_text(json.dumps(state))
    call(repo, "migrate", sid, "--pr-used", "0", "--review-used", "1", success=False)
    assert call(repo, "status", sid) == state


def test_relabelling_cannot_republish_cancelled_repair(repo, job, monkeypatch):
    sid, base, head, fix = job
    call(repo, "reserve-repair", sid, base, head, fix, "0", "--defect", "original")
    provider(monkeypatch, base, head)
    state = call(repo, "cancel-repair", sid, fix)
    call(repo, "reserve-repair", sid, base, head, fix, "1", "--defect", "other", success=False)
    assert call(repo, "status", sid) == state
    assert call(repo, "next", sid)["next"] == "replan-preserved-fix"


def test_migrated_cancellation_without_marker_preserves_fix(repo, job, monkeypatch):
    sid, base, head, fix = job
    call(repo, "reserve-repair", sid, base, head, fix, "0")
    provider(monkeypatch, base, head)
    state = call(repo, "cancel-repair", sid, fix)
    # 401 retained the reservation ledger but no explicit cancellation marker.
    state.pop("cancelled_fix")
    state["schema"] = 401
    grant = state["delivery_authorization"]
    grant["operations"].append("merge-request")
    grant["eligible_merge"] = True
    journal(state).write_text(json.dumps(state))
    call(repo, "migrate", sid, "--pr-used", "1", "--review-used", "0")
    assert call(repo, "next", sid)["next"] == "replan-preserved-fix"
    call(repo, "check-delivery", sid, "merge-request", success=False)
    call(repo, "reserve-repair", sid, base, head, fix, "1", "--defect", "new", success=False)
