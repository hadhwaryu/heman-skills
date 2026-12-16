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
