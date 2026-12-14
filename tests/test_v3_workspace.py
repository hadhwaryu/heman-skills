import json
import subprocess
import sys
from pathlib import Path

import pytest

CLI = Path(__file__).resolve().parents[1] / "skills/heman-dev/scripts/session.py"


def git(path, *args):
    return subprocess.check_output(["git", "-C", str(path), *args], text=True).strip()


@pytest.fixture
def repo(tmp_path):
    path = tmp_path / "repo"
    path.mkdir()
    git(path, "init", "-b", "trunk")
    git(path, "-c", "user.name=Test", "-c", "user.email=test@example.org",
        "commit", "--allow-empty", "-m", "initial")
    return path


def call(repo, *args, success=True):
    result = subprocess.run(
        [sys.executable, str(CLI), "--repo", str(repo), *args],
        capture_output=True, text=True, check=False,
    )
    assert (result.returncode == 0) is success, result.stderr
    return json.loads(result.stdout) if success else result.stderr


@pytest.mark.parametrize("lane", ["chat", "review", "audit"])
def test_read_only(repo, lane):
    before = git(repo, "worktree", "list", "--porcelain")
    assert call(repo, "start", lane)["phase"] == "read-only"
    assert git(repo, "worktree", "list", "--porcelain") == before
    assert not (repo / ".git/heman-dev").exists()


def test_feature_promotion_preserves_commits_and_dirty_files(repo):
    state = call(repo, "start", "feature")
    workspace = Path(state["workspace"])
    assert state["base_branch"] == "trunk"
    assert state["branch"] == f'wip/{state["id"]}'
    git(workspace, "-c", "user.name=Test", "-c", "user.email=test@example.org",
        "commit", "--allow-empty", "-m", "work")
    head = git(workspace, "rev-parse", "HEAD")
    (workspace / "notes").write_text("keep me")
    assert "phase" in call(repo, "transition", state["id"], "build", success=False)
    record_artifact(repo, state, "spec")
    updated = call(repo, "approve-spec", state["id"], "example")
    assert updated["branch"] == "feat/example"
    assert git(workspace, "rev-parse", "HEAD") == head
    assert (workspace / "notes").read_text() == "keep me"
    assert git(repo, "branch", "--show-current") == "trunk"


@pytest.mark.parametrize(("lane", "prefix"), [
    ("hotfix", "fix"), ("update", "update"), ("cleanup", "refactor"),
])
def test_named_lanes_and_collision(repo, lane, prefix):
    state = call(repo, "start", lane, "example")
    assert state["branch"] == f"{prefix}/example"
    assert "exists" in call(repo, "start", lane, "example", success=False)
    assert call(repo, "status", state["id"]) == state


def test_invalid_slug_never_creates_workspace(repo):
    assert "slug" in call(repo, "start", "update", "../outside", success=False)
    assert git(repo, "branch", "--list") == "* trunk"


def test_abort_is_repeatable_and_removes_only_owned_workspace(repo):
    state = call(repo, "start", "update", "example")
    assert call(repo, "abort", state["id"])["phase"] == "aborted"
    assert call(repo, "abort", state["id"])["phase"] == "aborted"
    assert not Path(state["workspace"]).exists()
    assert git(repo, "branch", "--list") == "* trunk"


@pytest.mark.parametrize("kind", ["untracked", "ignored", "commit"])
def test_abort_preserves_user_work(repo, kind):
    state = call(repo, "start", "hotfix", "keep")
    workspace = Path(state["workspace"])
    if kind == "commit":
        git(workspace, "-c", "user.name=Test", "-c", "user.email=test@example.org",
            "commit", "--allow-empty", "-m", "work")
    else:
        if kind == "ignored":
            (repo / ".git/info/exclude").write_text("notes\n")
        (workspace / "notes").write_text("keep me")
    assert "preserve" in call(repo, "abort", state["id"], success=False)
    assert workspace.is_dir()
    assert git(workspace, "branch", "--show-current") == "fix/keep"


def test_host_worktree_is_never_removed(repo):
    workspace = repo.parent / "host"
    git(repo, "worktree", "add", "--detach", str(workspace))
    state = call(workspace, "start", "update", "host", "--host-workspace")
    assert state["ownership"] == "host"
    assert "host" in call(repo, "abort", state["id"], success=False)
    assert workspace.is_dir()


def test_concurrent_sessions_are_isolated(repo):
    from concurrent.futures import ThreadPoolExecutor

    slugs = ["one", "two", "three"]
    with ThreadPoolExecutor() as pool:
        states = list(pool.map(lambda slug: call(repo, "start", "update", slug, "--base", "trunk"), slugs))
    assert len({state["id"] for state in states}) == len(slugs)
    assert len({state["workspace"] for state in states}) == len(slugs)
    for state in states:
        assert git(Path(state["workspace"]), "branch", "--show-current") == state["branch"]


def test_detached_primary_requires_an_explicit_base(repo):
    git(repo, "switch", "--detach")
    assert "default branch" in call(repo, "start", "update", "test", success=False)
    assert call(repo, "start", "update", "test", "--base", "trunk")["base_branch"] == "trunk"


def test_promotion_can_retry_with_new_slug_after_collision(repo):
    state = call(repo, "start", "feature")
    record_artifact(repo, state, "spec")
    git(repo, "branch", "feat/example")
    call(repo, "approve-spec", state["id"], "example", success=False)
    assert call(repo, "approve-spec", state["id"], "other")["branch"] == "feat/other"


def test_host_session_accepts_subdirectory_as_repository_argument(repo):
    workspace = repo.parent / "host"
    git(repo, "worktree", "add", "--detach", str(workspace))
    child = workspace / "folder"
    child.mkdir()
    state = call(child, "start", "update", "host", "--host-workspace")
    assert state["workspace"] == str(workspace)


def test_resume_provisions_missing_worktree_from_journal(repo):
    state = call(repo, "start", "update", "example")
    workspace = Path(state["workspace"])
    git(repo, "worktree", "remove", str(workspace))
    git(repo, "branch", "-d", "update/example")
    path = workspace.parent / "state.json"
    state["phase"] = "provisioning"
    path.write_text(json.dumps(state))
    assert call(repo, "list") == [state]
    assert call(repo, "resume", state["id"])["phase"] == "plan"
    assert git(workspace, "branch", "--show-current") == "update/example"


def test_record_artifacts_accepts_only_session_markdown(repo):
    state = call(repo, "start", "feature")
    workspace = Path(state["workspace"])
    (workspace / "proposal.md").write_text("# Proposal")
    archived = call(repo, "record", state["id"], "spec", "proposal.md")
    assert archived["spec"] == "proposal.md"
    assert "relative" in call(repo, "record", state["id"], "plan", "../plan.md", success=False)
    external = repo / "external.md"
    external.write_text("another file")
    (workspace / "external.md").symlink_to(external)
    assert "workspace" in call(repo, "record", state["id"], "plan", "external.md", success=False)


def test_sync_writes_only_remote_tracking_refs(repo):
    remote = repo.parent / "origin.git"
    remote.mkdir()
    git(remote, "init", "--bare")
    git(repo, "remote", "add", "origin", str(remote))
    git(repo, "push", "origin", "trunk")
    git(repo, "config", "--replace-all", "remote.origin.fetch", "+refs/heads/*:refs/heads/*")
    git(repo, "config", "fetch.pruneTags", "true")
    git(repo, "branch", "local-only")
    git(repo, "tag", "local-tag")
    assert call(repo, "sync")["status"] == "fetched"
    assert "local-only" in git(repo, "branch", "--list")
    assert git(repo, "tag", "--list") == "local-tag"
    assert git(repo, "rev-parse", "refs/remotes/origin/trunk") == git(repo, "rev-parse", "HEAD")


def record_artifact(repo, state, kind):
    file = Path(state["workspace"]) / (kind + ".md")
    file.write_text("Approved fixture " + kind)
    call(repo, "record", state["id"], kind, file.name)


def verify_suite(repo, sid):
    state = call(repo, "status", sid)
    head = git(state["workspace"], "rev-parse", "HEAD")
    return call(repo, "coordinate", sid, str(state["revision"]), "verified", "suite",
                state["base_commit"], head, "fixture")
