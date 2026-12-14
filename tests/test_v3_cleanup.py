"""Exercise local cleanup against real Git histories and a mocked provider."""
import sys
from pathlib import Path

import pytest

from test_v3_workspace import CLI, call, git, repo

sys.path.insert(0, str(CLI.parent))
from cleanup import cleanup_local


@pytest.fixture(autouse=True)
def local_target(monkeypatch):
    # This suite uses the local trunk as a provider. Remote target validation
    # runs separately against a file-only bare repository in test_v401_cleanup.
    monkeypatch.setattr("cleanup.target_tip", lambda path, base: git(path, "rev-parse", base))


def synthetic_result(repo):
    git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.org",
        "commit", "--allow-empty", "-m", "mock provider result")
    return git(repo, "rev-parse", "HEAD")


@pytest.mark.parametrize("strategy", ["merge", "squash", "rebase"])
def test_cleanup_uses_verified_pr_head_even_when_squashed(repo, strategy):
    state = call(repo, "start", "hotfix", "cleanup")
    workspace = Path(state["workspace"])
    (workspace / "file").write_text("fix")
    git(workspace, "add", "file")
    identity = ("-c", "user.name=Test", "-c", "user.email=test@example.org")
    git(workspace, *identity, "commit", "-m", "pr commit")
    head = git(workspace, "rev-parse", "HEAD")
    if strategy == "merge":
        git(repo, *identity, "merge", "--no-ff", state["branch"])
    elif strategy == "squash":
        git(repo, "merge", "--squash", state["branch"])
        git(repo, *identity, "commit", "-m", "squashed")
    else:
        git(repo, *identity, "commit", "--allow-empty", "-m", "base moved")
        git(repo, *identity, "cherry-pick", head)
    merged = {"merged": True, "head": head, "branch": state["branch"], "result": git(repo, "rev-parse", "HEAD")}
    state.update(pr={"number": 1, "head": head}, phase="shipped")
    cleanup_local(repo, state, merged, lambda: None)
    cleanup_local(repo, state, merged, lambda: None)
    assert state["phase"] == "complete"
    assert state["retirement"]["merged_head"] == head
    assert state["retirement"]["workspace"] and state["retirement"]["branch"]
    assert not workspace.exists()
    assert git(repo, "branch", "--list") == "* trunk"


@pytest.mark.parametrize("problem", ["unmerged", "wrong_head", "dirty", "extra_commit"])
def test_unproven_or_unique_work_is_preserved(repo, problem):
    state = call(repo, "start", "hotfix", "keep")
    workspace = Path(state["workspace"])
    head = git(workspace, "rev-parse", "HEAD")
    state.update(pr={"number": 1, "head": head}, phase="shipped")
    merged = {"merged": problem != "unmerged", "head": head, "branch": state["branch"], "result": synthetic_result(repo)}
    if problem == "wrong_head":
        merged["head"] = "a" * 40
    if problem == "dirty":
        (workspace / "local").write_text("keep me")
    if problem == "extra_commit":
        git(workspace, "-c", "user.name=Test", "-c", "user.email=test@example.org",
            "commit", "--allow-empty", "-m", "work")
    with pytest.raises(ValueError):
        cleanup_local(repo, state, merged, lambda: None)
    assert workspace.exists()
    assert git(workspace, "branch", "--show-current") == "fix/keep"


@pytest.mark.parametrize("moved", [False, True])
def test_remote_delete_respects_expected_tip(repo, moved):
    from cleanup import delete_remote_branch

    remote = repo.parent / "remote.git"
    remote.mkdir()
    git(remote, "init", "--bare")
    git(repo, "remote", "add", "origin", str(remote))
    git(repo, "push", "origin", "HEAD:refs/heads/fix/cleanup")
    head = git(repo, "rev-parse", "HEAD")
    if moved:
        git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.org",
            "commit", "--allow-empty", "-m", "new work")
        git(repo, "push", "origin", "HEAD:refs/heads/fix/cleanup")
        with pytest.raises(ValueError):
            delete_remote_branch(repo, "fix/cleanup", head)
        assert git(remote, "rev-parse", "refs/heads/fix/cleanup") != head
    else:
        delete_remote_branch(repo, "fix/cleanup", head)
        delete_remote_branch(repo, "fix/cleanup", head)
        assert not git(remote, "branch", "--list")


def test_remote_block_preserves_workspace(repo):
    state = call(repo, "start", "hotfix", "keep")
    workspace = Path(state["workspace"])
    head = git(workspace, "rev-parse", "HEAD")
    state.update(pr={"number": 1, "head": head}, phase="shipped")

    def denied():
        raise ValueError("remote deletion denied")

    with pytest.raises(ValueError, match="denied"):
        cleanup_local(repo, state, {"merged": True, "head": head, "branch": state["branch"], "result": synthetic_result(repo)},
                      lambda: None, retire_remote=denied)
    assert workspace.is_dir()
    assert git(workspace, "branch", "--show-current") == state["branch"]


@pytest.mark.parametrize("cross_repo", [False, True])
def test_provider_matches_same_repo_head(monkeypatch, cross_repo):
    import json
    import subprocess

    from cleanup import github_pr

    payload = {"number": 1, "state": "MERGED", "baseRefName": "trunk",
               "headRefName": "fix/test", "headRefOid": "a" * 40,
               "isCrossRepository": cross_repo, "mergeCommit": {"oid": "b" * 40}, "baseRefOid": "c" * 40}

    def fake_run(argv, **options):
        assert argv[:6] == ["gh", "pr", "view", "1", "--repo", "github.com/test/project"]
        assert options["timeout"] == 30
        return subprocess.CompletedProcess(argv, 0, json.dumps(payload))

    monkeypatch.setattr(subprocess, "run", fake_run)
    if cross_repo:
        with pytest.raises(ValueError, match="identity mismatch"):
            github_pr("test/project", 1, "trunk", "fix/test")
    else:
        receipt = github_pr("test/project", 1, "trunk", "fix/test")
        assert receipt["merged"]
        assert receipt["result"] == "b" * 40
        assert receipt["base_sha"] == "c" * 40


def test_cleanup_preserves_rewound_commits(repo):
    state = call(repo, "start", "hotfix", "keep")
    workspace = Path(state["workspace"])
    head = git(workspace, "rev-parse", "HEAD")
    git(workspace, "-c", "user.name=Test", "-c", "user.email=test@example.org",
        "commit", "--allow-empty", "-m", "work")
    git(workspace, "reset", "--hard", head)
    state.update(pr={"number": 1, "head": head}, phase="shipped")
    merged = {"merged": True, "head": head, "branch": state["branch"], "result": synthetic_result(repo)}
    with pytest.raises(ValueError, match="reflog"):
        cleanup_local(repo, state, merged, lambda: None)
    assert workspace.exists()


def test_host_cleanup_resumes_after_host_workspace_retirement(repo):
    workspace = repo.parent / "host"
    git(repo, "worktree", "add", "--detach", str(workspace))
    state = call(workspace, "start", "hotfix", "host", "--host-workspace")
    tip = git(workspace, "rev-parse", "HEAD")
    state.update(pr={"number": 1, "head": tip}, phase="shipped")
    merged = {"merged": True, "head": tip, "branch": state["branch"], "result": synthetic_result(repo)}
    with pytest.raises(ValueError, match="host"):
        cleanup_local(repo, state, merged, lambda: None)
    assert workspace.exists()
    git(repo, "worktree", "remove", str(workspace))
    cleanup_local(repo, state, merged, lambda: None)
    assert state["phase"] == "complete"
    assert state["retirement"]["merged_head"] == tip
    assert state["retirement"]["workspace"] and state["retirement"]["branch"]
    assert git(repo, "branch", "--list") == "* trunk"


@pytest.mark.parametrize("outcome", ["merged", "open", "moved", "active", "host", "offline"])
def test_reconcile_github_merge(repo, monkeypatch, outcome):
    import cleanup
    import session

    state = call(repo, "start", "hotfix", "direct")
    workspace = Path(state["workspace"])
    tip = git(workspace, "rev-parse", "HEAD")
    root = repo / ".git" / "heman-dev"
    path = root / state["id"] / "state.json"
    state.update(phase="shipped", pr={"number": 5, "repository": "test/project", "head": tip})
    if outcome == "host":
        state["ownership"] = "host"
    session.save(path, state)

    result_sha = synthetic_result(repo)

    def provider(*args):
        if outcome == "offline":
            raise ValueError("unavailable")
        return {"merged": outcome != "open", "result": result_sha, "head": "a"*40 if outcome == "moved" else tip,
                "branch": state["branch"]}

    deleted = []
    monkeypatch.setattr(cleanup, "github_repository", lambda repo: "test/project")
    monkeypatch.setattr(cleanup, "github_pr", provider)
    monkeypatch.setattr(cleanup, "delete_remote_branch", lambda *args: deleted.append(args))
    monkeypatch.setattr(session, "refresh_origin", lambda repo: None)
    active = workspace if outcome == "active" else repo
    result = session.reconcile(root, active)
    assert result[state["id"]] == {"merged": "complete", "open": "pending",
                                   "active": "active"}.get(outcome, "blocked")
    assert workspace.exists() == (outcome != "merged")
    assert bool(deleted) == (outcome == "merged")
    if outcome == "merged":
        assert session.reconcile(root, repo) == {}


def test_only_coding_starts_reconcile(repo):
    root = repo / ".git" / "heman-dev"
    journal = root / ("a" * 32)
    journal.mkdir(parents=True)
    (journal / "state.json").write_text("{}")
    import subprocess

    for lane in ("chat", "review", "audit", "update"):
        args = [sys.executable, str(CLI), "start", lane]
        if lane == "update":
            args.append("migration")
        result = subprocess.run(args, cwd=repo, capture_output=True, text=True, check=True)
        assert ("blocked" in result.stderr) == (lane == "update")


@pytest.mark.parametrize("field,value", [
    ("id", "mismatch"), ("ownership", "unexpected"), ("branch", "trunk"),
    ("repo", "/another/repository"), ("phase", "build"),
])
def test_reconcile_rejects_unrelated_records(repo, monkeypatch, field, value):
    import session

    state = call(repo, "start", "hotfix", "unrelated")
    root = repo / ".git" / "heman-dev"
    path = root / state["id"] / "state.json"
    state.update(phase="shipped", pr={"number": 1, "head": state["base_commit"]})
    state[field] = value
    session.save(path, state)
    monkeypatch.setattr(session, "cleanup_pr", lambda *a, **kw: pytest.fail("unsafe cleanup"))
    result = session.reconcile(root, repo)
    assert result == ({} if field == "phase" else {path.parent.name: "blocked"})


@pytest.mark.parametrize("problem", ["nested", "oversize", "fifo"])
def test_bad_journal_cannot_stall_coding_start(repo, problem):
    import os
    import subprocess

    journal = repo / ".git" / "heman-dev" / ("b" * 32)
    journal.mkdir(parents=True)
    path = journal / "state.json"
    if problem == "fifo":
        os.mkfifo(path)
    elif problem == "oversize":
        path.write_text('{"phase":"build"}' + " " * (1024 * 1024))
    else:
        path.write_text("[" * 20000 + "]" * 20000)
    result = subprocess.run([sys.executable, str(CLI), "start", "update", "safe"],
                            cwd=repo, timeout=5, capture_output=True, text=True)
    assert result.returncode == 0
    assert "blocked" in result.stderr


def detached_commit(workspace, branch):
    git(workspace, "switch", "--detach")
    git(workspace, "-c", "user.name=Test", "-c", "user.email=test@example.org",
        "commit", "--allow-empty", "-m", "unique detached work")
    tip = git(workspace, "rev-parse", "HEAD")
    git(workspace, "switch", branch)
    return tip


def test_abort_preserves_detached_work_until_anchored(repo):
    state = call(repo, "start", "hotfix", "keep-detached")
    work = Path(state["workspace"])
    detached = detached_commit(work, state["branch"])
    assert "reflog" in call(repo, "abort", state["id"], success=False)
    assert detached in git(work, "reflog", "show", "--format=%H", "HEAD")
    git(repo, "branch", "rescue", detached)
    assert call(repo, "abort", state["id"])["phase"] == "aborted"
    assert git(repo, "rev-parse", "rescue") == detached


@pytest.mark.parametrize("phase", ["shipped", "cleaning"])
def test_detached_history_blocks_remote_and_local_retirement(repo, phase):
    state = call(repo, "start", "hotfix", "detached")
    work = Path(state["workspace"])
    head = state["base_commit"]
    detached = detached_commit(work, state["branch"])
    state.update(pr={"number": 1, "head": head}, phase=phase)
    evidence = dict(merged=True, head=head, branch=state["branch"], result=synthetic_result(repo))
    retired = []
    with pytest.raises(ValueError, match="reflog"):
        cleanup_local(repo, state, evidence, lambda: None, retire_remote=lambda: retired.append(True))
    assert not retired and work.exists()
    assert detached in git(work, "reflog", "show", "--format=%H", "HEAD")
    git(repo, "update-ref", "refs/archive/detached", detached)
    cleanup_local(repo, state, evidence, lambda: None, retire_remote=lambda: retired.append(True))
    assert retired == [True] and not work.exists() and state["phase"] == "complete"
    assert git(repo, "rev-parse", "refs/archive/detached") == detached


def test_missing_head_reflog_preserves_workspace(repo):
    state = call(repo, "start", "hotfix", "no-log")
    work = Path(state["workspace"])
    git(work, "reflog", "expire", "--expire=all", "HEAD")
    assert "reflog" in call(repo, "abort", state["id"], success=False)
    assert work.is_dir()


def test_detachment_during_remote_retirement_prevents_local_removal(repo):
    state = call(repo, "start", "hotfix", "during")
    work = Path(state["workspace"])
    head = state["base_commit"]
    state.update(pr={"number": 1, "head": head}, phase="shipped")
    evidence = dict(merged=True, head=head, branch=state["branch"], result=synthetic_result(repo))
    with pytest.raises(ValueError, match="reflog"):
        cleanup_local(repo, state, evidence, lambda: None,
                      retire_remote=lambda: detached_commit(work, state["branch"]))
    assert work.exists() and state["retirement"]["remote"] is True
