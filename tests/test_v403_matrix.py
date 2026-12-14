"""Exercise each phase row on a real, isolated job, including interrupted writes."""
from argparse import Namespace
import json
from pathlib import Path

import pytest

from test_delivery_authorization import journal
from test_v3_workspace import CLI, call, git, repo
from test_v4_dashboard import local_provider

# Policy oracle. Never infer expected outcomes from the implementation.
PHASES = ("provisioning", "spec", "plan", "build", "verify", "shipped",
          "cleaning", "complete", "aborting", "aborted")
DIRECT = {"plan": {"build"}, "build": {"verify"}, "verify": {"build"}, "shipped": {"build"}}
OPERATIONS = {"publish": {"verify"}, "merge-request": {"shipped"}, "remediate": {"shipped"}}
IDENTITY = ("-c", "user.name=Test", "-c", "user.email=test@example.org")


@pytest.fixture
def dispatcher(monkeypatch):
    monkeypatch.syspath_prepend(str(CLI.parent))
    import session
    return session


def test_policy_inventory(dispatcher):
    assert dispatcher.TRANSITIONS == DIRECT
    assert dispatcher.DELIVERY_PHASES == OPERATIONS
    assert set(dispatcher.READ_ONLY) == {"chat", "review", "audit"}
    assert set(dispatcher.PREFIXES) == {"hotfix", "update", "cleanup"}


@pytest.mark.parametrize("lane", ["feature", "update", "cleanup", "hotfix"])
def test_start_and_resume_initial_phase(repo, lane):
    state = call(repo, "start", lane, "example")
    initial = {"feature": "spec", "update": "plan", "cleanup": "plan", "hotfix": "build"}[lane]
    assert state["phase"] == initial
    # Interrupted after worktree creation but before initial phase checkpoint.
    path = journal(state)
    path.write_text(json.dumps(state | {"phase": "provisioning"}))
    assert call(repo, "resume", state["id"])["phase"] == initial
    if initial == "spec":
        call(repo, "approve-spec", state["id"], "example", success=False)
    if initial == "plan":
        call(repo, "transition", state["id"], "build", success=False)
    assert call(repo, "abort", state["id"])["phase"] == "aborted"


def test_all_phase_pairs_and_delivery_operations(dispatcher, repo, tmp_path, monkeypatch):
    """Drive all ten rows without replacing the session state machine or Git."""
    remote, response = local_provider(repo, tmp_path, monkeypatch)
    for lane in ("chat", "review", "audit"):
        assert call(repo, "start", lane)["phase"] == "read-only"
        assert call(repo, "list") == []

    def start(lane):
        return call(repo, "start", lane, "example", "--base", "trunk", "--scope", "Filters",
                    "--operation", "publish", "--operation", "remediate", "--eligible-merge")

    pairs, gates = set(), set()

    def run(command, **args):
        request = Namespace(command=command, id=sid, **args)
        return dispatcher.mutate(path, request, path.parent.parent)

    def blocked(command, **args):
        before = path.read_bytes()
        with pytest.raises(ValueError):
            run(command, **args)
        assert path.read_bytes() == before, (command, args)

    def row(source):
        snapshot = run("status")
        assert snapshot["phase"] == source
        # Branch off each real checkpoint to test a hold, then restore the
        # disposable fixture byte-for-byte before exercising its live edges.
        original = path.read_bytes()
        run("decide", revision=snapshot["revision"], action="hold",
            reason="Pause job", operation=None, affected=[])
        for target in PHASES:
            blocked("transition", phase=target)
        for operation in OPERATIONS:
            blocked("check-delivery", operation=operation)
        for command in ("abort", "cleanup", "resume"):
            blocked(command)
        path.write_bytes(original)
        for operation, allowed in OPERATIONS.items():
            if source in allowed:
                assert operation in run("check-delivery", operation=operation)["operations"]
            else:
                blocked("check-delivery", operation=operation)
            gates.add((source, operation))
        if source != "spec":
            blocked("approve-spec", slug="unexpected")
        if source != "verify":
            blocked("record-pr", number=142)
        if source in ("shipped", "cleaning", "complete"):
            blocked("abort")
        else:
            blocked("cleanup")
        for target in (*PHASES, "read-only", "unknown"):
            if target not in DIRECT.get(source, set()):
                blocked("transition", phase=target)
                pairs.add((source, target))
        if source == "verify":
            run("coordinate", action="retry", revision=1, key="review", values=["adjust", "review"])
        if source == "shipped":
            run("coordinate", action="retry", revision=1, key="ci", values=["adapt"])
        for target in DIRECT.get(source, set()):
            assert run("transition", phase=target)["phase"] == target
            pairs.add((source, target))

    def interrupt(command, checkpoint):
        # Crash after a durable journal write, before the next destructive step.
        save = dispatcher.save

        def interrupt_save(file, state):
            save(file, state)
            if state["phase"] == checkpoint:
                raise InterruptedError("injected")

        with monkeypatch.context() as temporary:
            temporary.setattr(dispatcher, "save", interrupt_save)
            with pytest.raises(InterruptedError, match="injected"):
                run(command)

    def candidate(label):
        (work / "feature").write_text(label)
        git(work, "add", ".")
        git(work, *IDENTITY, "commit", "-m", label)
        head = git(work, "rev-parse", "HEAD")
        row("build")
        assert not run("status").get("verified")
        blocked("check-delivery", operation="publish")
        run("coordinate", action="verified", revision=1, key="suite", values=[base, head, "linux"])
        assert run("status")["verified"]
        assert "publish" in run("check-delivery", operation="publish")["operations"]
        return head

    def publish(head):
        git(work, "push", "origin", branch)
        assert git(remote, "rev-parse", branch) == head
        response.write_text(json.dumps(pr | {"headRefOid": head}))
        assert run("record-pr", number=142)["phase"] == "shipped"
        blocked("cleanup")  # Open PR.
        assert work.exists()

    state = start("feature")
    path, sid, work = journal(state), state["id"], Path(state["workspace"])
    dispatcher.save(path, state | {"phase": "provisioning"})
    row("provisioning")
    run("resume")
    row("spec")
    (work / "docs/features").mkdir(parents=True)
    (work / "docs/features/filters.md").write_text("Remember filters")
    run("record", kind="spec", path="docs/features/filters.md")
    # Interrupt between the actual rename and the promotion checkpoint.
    real_git = dispatcher.git

    def interrupt_promotion(location, *args, **kwargs):
        value = real_git(location, *args, **kwargs)
        if args[:2] == ("branch", "-m"):
            raise InterruptedError("renamed")
        return value

    with monkeypatch.context() as temporary:
        temporary.setattr(dispatcher, "git", interrupt_promotion)
        with pytest.raises(InterruptedError, match="renamed"):
            run("approve-spec", slug="filters")
    blocked("next")
    resumed = run("resume")
    assert resumed["spec_approved"] and resumed["branch"] == "feat/filters"
    branch = resumed["branch"]
    (work / "plan.md").write_text("Check persistence")
    run("record", kind="plan", path="plan.md")
    row("plan")
    base = state["base_commit"]
    candidate("rejected by reviewer")
    row("verify")  # Return to build for a review correction.
    pr = dict(number=142, baseRefName="trunk", baseRefOid=base, headRefName=branch,
              state="OPEN", isCrossRepository=False)
    publish(candidate("fails synthetic CI"))
    row("shipped")
    final = candidate("passes synthetic CI")
    publish(final)
    git(repo, *IDENTITY, "merge", "--no-ff", "-m", "approved", branch)
    git(repo, "push", "origin", "trunk")
    result = git(remote, "rev-parse", "trunk")
    response.write_text(json.dumps(pr | dict(state="MERGED", headRefOid=final,
                                              mergeCommit={"oid": result})))
    interrupt("cleanup", "cleaning")
    row("cleaning")
    done = run("cleanup")
    assert done["retirement"]["result"] == result
    assert done["coordination"]["limits"] == {"pr": 1, "review": 1}
    assert not work.exists() and not git(remote, "branch", "--list", branch)
    row("complete")
    assert run("cleanup") == done

    state = start("hotfix")
    path, sid = journal(state), state["id"]
    interrupt("abort", "aborting")
    row("aborting")
    aborted = run("abort")
    assert not Path(state["workspace"]).exists()
    row("aborted")
    assert run("abort") == aborted
    assert pairs == {(src, dst) for src in PHASES for dst in (*PHASES, "read-only", "unknown")}
    assert gates == {(src, op) for src in PHASES for op in OPERATIONS}


@pytest.mark.parametrize("renamed", [True, False])
def test_only_resume_reconciles_pending_promotion(repo, renamed):
    state = call(repo, "start", "feature")
    work, sid = Path(state["workspace"]), state["id"]
    (work / "spec.md").write_text("proposed")
    state = call(repo, "record", sid, "spec", "spec.md")
    state["promotion"] = "feat/recovery"
    journal(state).write_text(json.dumps(state))
    if renamed:
        git(work, "branch", "-m", state["promotion"])
    call(repo, "transition", sid, "shipped", success=False)
    assert call(repo, "status", sid) == state
    recovered = call(repo, "resume", sid)
    assert not recovered.get("promotion")
    assert call(repo, "next", sid)["next"] == ("plan" if renamed else "spec")


def test_abort_rechecks_ignored_files_after_checkpoint(dispatcher, repo, monkeypatch):
    state = call(repo, "start", "hotfix", "race")
    work, path = Path(state["workspace"]), journal(state)
    (repo / ".git/info/exclude").write_text("personal.txt\n")
    save = dispatcher.save

    def intervene(file, current):
        save(file, current)
        if current["phase"] == "aborting":
            (work / "personal.txt").write_text("keep")

    monkeypatch.setattr(dispatcher, "save", intervene)
    with pytest.raises(ValueError, match="ignored"):
        dispatcher.mutate(path, Namespace(command="abort", id=state["id"]), path.parent.parent)
    assert (work / "personal.txt").read_text() == "keep"


def test_open_pr_must_match_verified_base(repo, tmp_path, monkeypatch):
    from test_v3_workspace import verify_suite
    remote, response = local_provider(repo, tmp_path, monkeypatch)
    state = call(repo, "start", "hotfix", "base", "--base", "trunk")
    sid = state["id"]
    call(repo, "transition", sid, "verify")
    verify_suite(repo, sid)
    pr = dict(number=142, baseRefName="trunk", headRefName=state["branch"],
              headRefOid=state["base_commit"], state="OPEN", isCrossRepository=False)
    for item in (pr | {"baseRefOid": "f"*40}, pr):
        response.write_text(json.dumps(item))
        call(repo, "record-pr", sid, "142", success=False)
    assert call(repo, "status", sid)["phase"] == "verify"


@pytest.mark.parametrize("flag", ["--assume-unchanged", "--skip-worktree"])
def test_hidden_tracked_changes_block_verification_and_abort(repo, flag):
    (repo / "tracked").write_text("original")
    git(repo, "add", "tracked")
    git(repo, *IDENTITY, "commit", "-m", "tracked")
    state = call(repo, "start", "hotfix", "masked")
    work, sid, base = Path(state["workspace"]), state["id"], state["base_commit"]
    git(work, "update-index", flag, "tracked")
    (work / "tracked").write_text("keep")
    call(repo, "transition", sid, "verify")
    call(repo, "coordinate", sid, "1", "verified", "suite", base, base, "linux", success=False)
    call(repo, "abort", sid, success=False)
    assert (work / "tracked").read_text() == "keep"
