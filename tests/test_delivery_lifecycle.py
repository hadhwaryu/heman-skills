"""Real worktrees and bare remote. Only GitHub PR identity is simulated."""
from pathlib import Path
import os
import subprocess
import sys

import pytest
from test_v3_workspace import CLI, call, git, repo

sys.path.insert(0, str(CLI.parent))
import cleanup
import session

RUNNER = CLI.parents[3] / "tools" / "test_worktree.py"
IDENTITY = ("-c", "user.name=Test", "-c", "user.email=test@example.org")


def run_tests(work):
    env = os.environ.copy()
    for key in ("PYTHONDONTWRITEBYTECODE", "COVERAGE_FILE", "PYTEST_ADDOPTS"):
        env.pop(key, None)
    return subprocess.run([sys.executable, str(RUNNER)], cwd=work, env=env,
                          capture_output=True, text=True, timeout=45)


@pytest.mark.parametrize("case", ["clean", "ignored", "deleted", "offline", "interrupt", "recreated", "lost-confirmation", "lost-recreated"])
def test_verified_retirement_after_python_tests(repo, monkeypatch, case):
    state = call(repo, "start", "hotfix", "shortcut")
    work = Path(state["workspace"])
    branch = state["branch"]
    (work / ".gitignore").write_text(".coverage*\n__pycache__/\n.pytest_cache/\n")
    (work / "test_save.py").write_text("def test_save(): assert True\n")
    (work / "pytest.ini").write_text("[pytest]\naddopts = --cov=.\n")
    git(work, "add", ".")
    git(work, *IDENTITY, "commit", "-m", "fix shortcut")
    head = git(work, "rev-parse", "HEAD")
    result = run_tests(work)
    assert result.returncode == 0, result.stderr + result.stdout
    assert "1 passed" in result.stdout
    assert not git(work, "status", "--porcelain", "--ignored")
    remote = repo.parent / "remote.git"
    git(repo, "init", "--bare", str(remote))
    git(repo, "remote", "add", "origin", str(remote))
    git(repo, "push", "origin", "trunk", branch)
    git(repo, "merge", "--squash", branch)
    git(repo, *IDENTITY, "commit", "-m", "squash")
    git(repo, "push", "origin", "trunk")
    root = repo / ".git/heman-dev"
    state.update(phase="shipped", pr=dict(repository="test/project", number=1, head=head))
    session.save(root / state["id"] / "state.json", state)
    evidence = dict(merged=True, head=head, result=git(repo, "rev-parse", "HEAD"), branch=branch)
    monkeypatch.setattr(cleanup, "github_repository", lambda path: "test/project")
    if case == "offline":
        def unavailable(*args):
            raise ValueError("offline")
        monkeypatch.setattr(cleanup, "github_pr", unavailable)
        assert session.reconcile(root, repo)[state["id"]] == "blocked"
        assert work.exists()
    monkeypatch.setattr(cleanup, "github_pr", lambda *args: evidence)
    if case == "deleted":
        git(repo, "push", "origin", "--delete", branch)
    if case == "ignored":
        saved = work / ".coverage.personal"
        saved.write_text("preserve")
        assert session.reconcile(root, repo)[state["id"]] == "blocked"
        assert saved.read_text() == "preserve"
        assert git(remote, "rev-parse", branch) == head
        return
    if case in ("interrupt", "recreated", "lost-confirmation", "lost-recreated"):
        journal = root / state["id"] / "state.json"
        save = session.save

        def interrupt(path, data):
            save(path, data)
            if data.get("retirement", {}).get("remote"):
                raise InterruptedError

        delete = cleanup.delete_remote_branch

        def lose_confirmation(*args):
            delete(*args)
            raise InterruptedError

        if case.startswith("lost-"):
            monkeypatch.setattr(cleanup, "delete_remote_branch", lose_confirmation)
        else:
            monkeypatch.setattr(session, "save", interrupt)
        with pytest.raises(InterruptedError):
            session.cleanup_pr(repo / ".git", journal, state)
        assert work.exists() and not git(remote, "branch", "--list", branch)
        monkeypatch.setattr(session, "save", save)
        monkeypatch.setattr(cleanup, "delete_remote_branch", delete)
        state = call(repo, "status", state["id"])
        if case.endswith("recreated"):
            git(repo, "push", "origin", branch)
            with pytest.raises(ValueError, match="recreated"):
                session.cleanup_pr(repo / ".git", journal, state)
            assert work.exists() and git(remote, "rev-parse", branch) == head
            return
        session.cleanup_pr(repo / ".git", journal, state)
        assert state["phase"] == "complete"
    else:
        assert session.reconcile(root, repo)[state["id"]] == "complete"
    assert not work.exists()
    assert not git(repo, "branch", "--list", branch)
    assert not git(remote, "branch", "--list", branch)
    assert session.reconcile(root, repo) == {}


def test_failed_run_preserves_existing_output(tmp_path):
    saved = tmp_path / ".coverage"
    saved.write_text("existing")
    (tmp_path / "test_bad.py").write_text("def test_bad(): assert False\n")
    result = run_tests(tmp_path)
    assert result.returncode == 1 and "1 failed" in result.stdout
    assert saved.read_text() == "existing"


def test_branch_recreated_during_delete(repo, monkeypatch):
    head = git(repo, "rev-parse", "HEAD")
    actual = session.git
    def fake(path, command, *args):
        if command == "ls-remote":
            return head + "\trefs/heads/fix/example"
        if command == "push":
            return ""
        return actual(path, command, *args)
    monkeypatch.setattr(session, "git", fake)
    with pytest.raises(ValueError, match="still exists"):
        cleanup.delete_remote_branch(repo, "fix/example", head)
