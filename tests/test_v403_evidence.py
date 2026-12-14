"""Guard the boundaries between planning, lead checks and publication."""
import json
from pathlib import Path

import pytest

from test_delivery_authorization import journal
from test_v3_workspace import call, git, repo
from test_v4_session import decide, job
from test_v401_delivery import job as repair


@pytest.mark.parametrize("kind", ["spec", "plan"])
def test_approval_requires_unchanged_recorded_artifact(repo, kind):
    lane = "feature" if kind == "spec" else "update"
    state = call(repo, "start", lane, "example")
    sid = state["id"]
    approve = ("approve-spec", sid, "example") if kind == "spec" else ("transition", sid, "build")
    call(repo, *approve, success=False)
    file = Path(state["workspace"]) / "proposal.md"
    file.write_text("  ")
    call(repo, "record", sid, kind, file.name, success=False)
    file.write_text("draft")
    call(repo, "record", sid, kind, file.name)
    file.write_text("changed")
    call(repo, *approve, success=False)
    file.unlink()
    call(repo, *approve, success=False)
    file.write_text("approved")
    call(repo, "record", sid, kind, file.name)
    assert call(repo, *approve)[kind + "_approved"]
    file.write_text("replaced")
    call(repo, "record", sid, kind, file.name, success=False)


@pytest.mark.parametrize("drift", ["dirty", "head", "base", "workers", "build"])
def test_initial_delivery_needs_current_lead_evidence(repo, drift):
    state = job(repo)
    sid, base, work = state["id"], state["base_commit"], Path(state["workspace"])
    assert not call(repo, "transition", sid, "verify").get("verified")
    assert call(repo, "next", sid)["next"] == "verify-candidate"
    call(repo, "check-delivery", sid, "publish", success=False)
    args = ("coordinate", sid, "1")
    verified = (*args, "verified", "suite", base, base, "linux")
    assert call(repo, *verified)["verified"]
    call(repo, "check-delivery", sid, "publish")
    if drift == "dirty":
        (work / "untracked").write_text("changed")
    elif drift in ("head", "base"):
        git(work if drift == "head" else repo, "-c", "user.name=Test",
            "-c", "user.email=test@example.org", "commit", "--allow-empty", "-m", "changed")
    elif drift == "workers":
        call(repo, *args, "assign", "a", "resource")
        assert call(repo, "next", sid)["next"] == "resolve-workers"
        call(repo, *verified, success=False)
        call(repo, *args, "finish", "a")
    else:
        call(repo, "transition", sid, "build")
        call(repo, "transition", sid, "verify")
    call(repo, "check-delivery", sid, "publish", success=False)
    assert call(repo, "next", sid)["next"] == "verify-candidate"


def test_expired_local_only_guidance_survives(repo):
    state = job(repo)
    sid = state["id"]
    call(repo, "transition", sid, "verify")
    state = decide(repo, state, "local-only")
    grant = state["delivery_authorization"]
    for key in ("issued_at", "expires_at"):
        grant[key] -= 100000
    journal(state).write_text(json.dumps(state))
    result = call(repo, "next", sid)
    assert result["operations"] == [] and result["next"] == "check-direct-instructions"
    call(repo, "check-delivery", sid, "publish", success=False)


def test_migrated_402_preserves_spent_slots_and_requires_fresh_evidence(repo, repair):
    sid, *_ = repair
    state = call(repo, "coordinate", sid, "1", "retry", "bug", "fix")
    state.update(schema=402, verified=True)
    journal(state).write_text(json.dumps(state))
    call(repo, "resume", sid, success=False)
    migrated = call(repo, "migrate", sid)
    assert migrated["schema"] == 403 and not migrated.get("verified")
    assert migrated["coordination"]["limits"]["pr"] == 1
    assert migrated["lead_retry"] == state["lead_retry"]


def test_exhausted_operator_only_rechecks_the_exact_pending_fix(repo, repair, monkeypatch):
    sid, base, head, fix = repair
    state = call(repo, "reserve-repair", sid, base, head, fix, "2")
    assert call(repo, "check-delivery", sid, "remediate")["pull_request"]["head"] == head
    work = Path(state["workspace"])
    (work / "untracked").write_text("changed")
    call(repo, "check-delivery", sid, "remediate", success=False)
    (work / "untracked").unlink()
    monkeypatch.setenv("PR", json.dumps(dict(number=8, state="OPEN", baseRefName="trunk",
                       baseRefOid=base, headRefName="fix/repair", headRefOid=head,
                       isCrossRepository=False)))
    call(repo, "cancel-repair", sid, fix)
    assert call(repo, "next", sid)["next"] == "retry-limit"
    call(repo, "check-delivery", sid, "remediate", success=False)


@pytest.mark.parametrize("schema", [None, 4, 401, 402])
def test_legacy_interrupted_rename_preserved_before_migration(repo, schema):
    state = call(repo, "start", "feature")
    work = Path(state["workspace"])
    (work / "spec.md").write_text("historical proposal")
    state.update(spec="spec.md", promotion="feat/historical")
    git(work, "branch", "-m", state["promotion"])
    path = journal(state)
    if schema is None:
        for key in ("schema", "revision", "held", "decisions"):
            state.pop(key)
        path.with_name("lock").unlink()
    else:
        state["schema"] = schema
    path.write_text(json.dumps(state))
    assert "promotion" in call(repo, "migrate", state["id"], success=False)
    assert call(repo, "status", state["id"]) == state
    assert path.with_name("lock").exists() == (schema is not None)


@pytest.mark.parametrize("flag", ["--assume-unchanged", "--skip-worktree"])
def test_operator_rejects_hidden_edits_before_and_after_reservation(repo, repair, flag):
    sid, base, head, fix = repair
    work = Path(call(repo, "status", sid)["workspace"])
    reserve = ("reserve-repair", sid, base, head, fix, "2")
    git(work, "update-index", flag, "README.md")
    call(repo, *reserve, success=False)
    git(work, "update-index", flag.replace("--", "--no-"), "README.md")
    state = call(repo, *reserve)
    git(work, "update-index", flag, "README.md")
    (work / "README.md").write_text("keep")
    call(repo, "check-delivery", sid, "remediate", success=False)
    assert call(repo, "status", sid) == state
