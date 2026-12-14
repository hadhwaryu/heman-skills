"""HD4-04. Provider status and the submitted head alone do not prove integration."""
import sys
from pathlib import Path

import pytest

from test_v3_workspace import CLI, call, git, repo

sys.path.insert(0, str(CLI.parent))
import cleanup
import session

IDENTITY = ("-c", "user.name=Test", "-c", "user.email=test@example.org")


@pytest.mark.parametrize("problem", ["wrong-tree", "missing", "malformed", "off-target", "wrong-parent"])
def test_automatic_cleanup_requires_verified_result(repo, monkeypatch, problem):
    state = call(repo, "start", "hotfix", "preserve")
    work = Path(state["workspace"])
    (work / "fix").write_text("approved")
    git(work, "add", "fix")
    git(work, *IDENTITY, "commit", "-m", "approved")
    head = git(work, "rev-parse", "HEAD")
    state.update(phase="shipped", pr=dict(number=3, head=head, repository="example/project"))
    root = repo / ".git/heman-dev"
    journal = root / state["id"] / "state.json"
    session.save(journal, state)
    remote = repo.parent / "remote.git"
    git(repo, "init", "--bare", str(remote))
    git(repo, "remote", "add", "origin", str(remote))
    git(repo, "push", "origin", "trunk", state["branch"])
    git(repo, "merge", "--squash", state["branch"])
    if problem == "wrong-tree":
        (repo / "fix").write_text("unexpected")
        git(repo, "add", "fix")
    git(repo, *IDENTITY, "commit", "-m", "squash")
    result = git(repo, "rev-parse", "HEAD")
    if problem == "wrong-parent":
        unrelated = git(repo, *IDENTITY, "commit-tree", "HEAD^{tree}", "-m", "stray")
        git(repo, *IDENTITY, "merge", "--allow-unrelated-histories", "--no-ff", "-m", "wrong", unrelated)
        result = git(repo, "rev-parse", "HEAD")
    if problem != "off-target":
        git(repo, "push", "origin", "trunk")
    evidence = dict(merged=True, head=head, branch=state["branch"], result=result)
    if problem == "missing":
        del evidence["result"]
    elif problem == "malformed":
        evidence["result"] = "HEAD"
    monkeypatch.setattr(cleanup, "github_repository", lambda path: "example/project")
    monkeypatch.setattr(cleanup, "github_pr", lambda *args: evidence)
    assert session.reconcile(root, repo)[state["id"]] == "blocked"
    assert git(work, "rev-parse", "HEAD") == git(remote, "rev-parse", state["branch"]) == head
    assert call(repo, "status", state["id"])["cleanup_blocked"]


def test_verify_multicommit_rebase_after_target_advanced(repo):
    state = call(repo, "start", "hotfix", "rewrite")
    work = Path(state["workspace"])
    revisions = []
    for content in ("v1", "v2"):
        (work / "file").write_text(content)
        git(work, "add", "file")
        git(work, *IDENTITY, "commit", "-m", content)
        revisions.append(git(work, "rev-parse", "HEAD"))
    (repo / "upstream").write_text("independent change")
    git(repo, "add", "upstream")
    git(repo, *IDENTITY, "commit", "-m", "base moved")
    git(repo, *IDENTITY, "cherry-pick", *revisions)
    result = git(repo, "rev-parse", "HEAD")
    git(repo, *IDENTITY, "commit", "--allow-empty", "-m", "after integration")
    remote = repo.parent / "remote.git"
    git(repo, "init", "--bare", str(remote))
    git(repo, "remote", "add", "origin", str(remote))
    git(repo, "push", "origin", "trunk")
    assert cleanup.verified_result(repo, "trunk", revisions[-1], result) == git(
        repo, "rev-parse", f"{result}^{{tree}}")


def test_rebase_fallback_cannot_hide_deleted_target_work(repo):
    state = call(repo, "start", "hotfix", "preserve-target")
    work = Path(state["workspace"])
    for content in ("v1", "v2"):
        (work / "file").write_text(content)
        git(work, "add", "file")
        git(work, *IDENTITY, "commit", "-m", content)
    head = git(work, "rev-parse", "HEAD")
    (repo / "upstream").write_text("keep")
    git(repo, "add", "upstream")
    git(repo, *IDENTITY, "commit", "-m", "unrelated upstream change")
    git(repo, "merge", "--squash", head)
    git(repo, "rm", "upstream")
    git(repo, *IDENTITY, "commit", "-m", "incorrect squash")
    result = git(repo, "rev-parse", "HEAD")
    remote = repo.parent / "remote.git"
    git(repo, "init", "--bare", str(remote))
    git(repo, "remote", "add", "origin", str(remote))
    git(repo, "push", "origin", "trunk")
    with pytest.raises(ValueError):
        cleanup.verified_result(repo, "trunk", head, result)
