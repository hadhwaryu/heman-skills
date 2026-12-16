import subprocess
from threading import Barrier

import pytest

from tools import verify_delivery as v
from test_v3_workspace import git, repo


def commit(repo):
    git(repo, "add", ".")
    git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-m", "sample")
    return git(repo, "rev-parse", "HEAD")


@pytest.mark.parametrize("case", ["ok", "mixed", "dirty", "mode", "wrong-base", "fork", "added", "deleted"])
def test_only_clean_existing_readme(repo, monkeypatch, case):
    monkeypatch.chdir(repo)
    doc = repo / "README.md"
    (repo / "other").write_text("base")
    if case != "added":
        doc.write_text("old")
    base = commit(repo)
    git(repo, "remote", "add", "origin", v.ORIGIN if case != "fork" else "other")
    git(repo, "update-ref", "refs/remotes/origin/main", base)
    doc.write_text("new")
    if case == "mixed":
        (repo / "other").write_text("changed")
    if case == "mode":
        doc.chmod(0o755)
    if case == "deleted":
        doc.unlink()
    head = commit(repo)
    if case == "dirty":
        (repo / "unexpected").touch()
    if case == "wrong-base":
        base = head
    assert v.eligible(base) == (case == "ok")
    assert not v.eligible("--help")


def test_parallel_failure_is_not_lost():
    barrier = Barrier(2, timeout=5)
    def check(command):
        barrier.wait()
        return command
    assert not v.parallel({"test": 0, "scan": 1}, check)
    assert v.parallel({"test": 0, "scan": 0}, check)


def test_bounded_idle_guard(monkeypatch):
    calls = []
    class Guard:
        def terminate(self):
            calls.append("stop")
        def wait(self, timeout):
            calls.append("wait")
    monkeypatch.setattr(v.sys, "platform", "darwin")
    monkeypatch.setattr(subprocess, "Popen", lambda args: calls.append(args) or Guard())
    with pytest.raises(ValueError), v.awake():
        raise ValueError
    assert calls == [["/usr/bin/caffeinate", "-i", "-t", "1200"], "stop", "wait"]


def test_unknown_elapsed_is_not_called_sleep():
    assert v.elapsed((10, 1), (80, 11)) == (70, 10, 60)
    assert v.elapsed((10, 1), (5, 11)) == (None, 10, None)


def test_both_profiles_keep_security():
    full, docs = v.commands(False), v.commands(True)
    assert full.keys() == docs.keys() == {"tests", "bandit", "history", "files"}
    for name in ("bandit", "history", "files"):
        assert full[name] == docs[name]
    assert "tests/security" in docs["tests"]
    assert "tests/test_skill_readmes.py" in docs["tests"]
    assert "tools/test_worktree.py" in full["tests"]


def test_dirty_checkout_never_launches_checks(repo, monkeypatch):
    monkeypatch.chdir(repo)
    monkeypatch.setattr(v.sys, "argv", ["verify_delivery.py"])
    monkeypatch.setattr(v, "parallel", lambda *_: pytest.fail("started dirty checks"))
    (repo / "untracked").touch()
    assert v.main() == 1


@pytest.mark.skipif(v.os.name != "posix", reason="POSIX process groups")
def test_timeout_stops_nested_process(tmp_path):
    import time
    from threading import Event

    ready = tmp_path / "ready"
    stopped = tmp_path / "stopped"
    child = f"""
import signal, time
from pathlib import Path
def stop(*args):
    Path({str(stopped)!r}).touch()
    raise SystemExit
signal.signal(signal.SIGTERM, stop)
Path({str(ready)!r}).touch()
time.sleep(8)
"""
    parent = f"import subprocess, sys; subprocess.run([sys.executable, '-c', {child!r}])"
    with pytest.raises(subprocess.TimeoutExpired):
        v.run_check([v.sys.executable, "-c", parent], v.os.environ, Event(), timeout=2)
    assert ready.exists()
    for _ in range(20):
        if stopped.exists():
            break
        time.sleep(0.05)
    assert stopped.exists()


@pytest.mark.parametrize("case", [
    "ok", "mixed", "dirty", "mode", "fork", "push", "stale", "metadata", "body",
    "sensitive", "added", "foreign", "extra-commit", "tree", "head", "encoding",
])
def test_reviewed_guide(repo, monkeypatch, case):
    monkeypatch.chdir(repo)
    name = "exec-summary" if case != "foreign" else "another"
    root = repo / "skills" / "situational" / name
    root.mkdir(parents=True)
    guide, skill = root / "README.md", root / "SKILL.md"
    if case != "added":
        guide.write_text("Original")
    skill.write_text(f"---\nname: {name}\ndescription: Test\n---\nExample\n")
    base = commit(repo)
    git(repo, "remote", "add", "origin", v.ORIGIN if case != "fork" else "other")
    if case == "push":
        git(repo, "remote", "set-url", "--push", "origin", "other")
    guide.write_text("New example" if case != "sensitive" else "Change permissions")
    if case == "encoding":
        guide.write_bytes(b"\xff")
    if case == "mixed":
        (repo / "other").touch()
    if case == "mode":
        guide.chmod(0o755)
    if case == "extra-commit":
        commit(repo)
    version = "2.0.0" if case == "metadata" else "1.0.0"
    skill.write_text(skill.read_text().replace("\n---", f'\nmetadata:\n  version: "{version}"\n---')
                     + ("extra" if case == "body" else ""))
    head = commit(repo)
    tree = git(repo, "rev-parse", "HEAD^{tree}")
    git(repo, "update-ref", "refs/remotes/origin/main", head if case == "stale" else base)
    if case == "dirty":
        (repo / "unexpected").touch()
    review = [base, head if case != "head" else base, tree if case != "tree" else head]
    assert v.guide_eligible(*review) == (case == "ok")
    assert not v.guide_eligible("--help", head, tree)


def test_guide_security_and_release_checks():
    full, guide = v.commands(False), v.commands(False, guide=True)
    assert full.keys() == guide.keys()
    for scan in ("bandit", "history", "files"):
        assert guide[scan] == full[scan]
    assert set(v.commands(True)["tests"]) <= set(guide["tests"])
    for suite in ("confirmed_skill", "catalog_versions", "watch_release", "catalog_watcher",
                  "install_watcher", "dev_release_flow"):
        assert f"tests/test_{suite}.py" in guide["tests"]


@pytest.mark.parametrize("case", ["focused", "fallback", "drift", "failed"])
def test_guide_runner(repo, monkeypatch, case):
    monkeypatch.chdir(repo)
    review = [x * 40 for x in "abc"]
    monkeypatch.setattr(v.sys, "argv", ["verify_delivery.py", "--reviewed-guide", *review])
    calls = []

    def eligible(*args):
        assert list(args) == review
        calls.append(args)
        return case != "fallback" and (case != "drift" or len(calls) == 1)

    def run(checks, _):
        assert ("tools/test_worktree.py" in checks["tests"]) == (case == "fallback")
        return case != "failed"

    monkeypatch.setattr(v, "guide_eligible", eligible)
    monkeypatch.setattr(v, "parallel", run)
    assert v.main() == int(case in ("drift", "failed"))
    assert len(calls) == (1 if case == "fallback" else 2)
