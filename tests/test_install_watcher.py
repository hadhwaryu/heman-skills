"""Never run launchctl or touch the user's installation in tests."""
import plistlib
import subprocess
from pathlib import Path

import pytest

from automation import install_watcher as installer


@pytest.fixture
def setup(tmp_path, monkeypatch):
    home = tmp_path / "home"
    source = tmp_path / "trusted"
    source.mkdir()
    for name in ("watch_release.py", "activate_release.py", "confirmed_skill.py", "excluded.py"):
        (source / name).write_text("pass\n")
    root = home / ".agents/heman-activation"
    root.mkdir(parents=True, mode=0o700)
    plist = home / "Library/LaunchAgents" / (installer.LABEL + ".plist")
    plist.parent.mkdir(parents=True)
    calls = []
    state = {"loaded": False, "busy": False, "fail": False}

    def mock(cmd, *, capture_output, timeout, text):
        assert cmd[0] == "/bin/launchctl" and 0 < timeout <= 30
        action = cmd[1]
        calls.append(action)
        if action == "print":
            if not state["loaded"]:
                return subprocess.CompletedProcess(cmd, 113, "")
            phase = "running" if state["busy"] else "not running"
            return subprocess.CompletedProcess(cmd, 0, f"\tpath = {plist}\n\tstate = {phase}\n")
        if action == "bootout":
            assert state["loaded"]
            state["loaded"] = False
        else:
            assert action == "bootstrap" and not state["loaded"] and Path(cmd[-1]) == plist
            if state["fail"]:
                state["fail"] = False
                return subprocess.CompletedProcess(cmd, 1)
            state["loaded"] = True
        if state.get("timeout") == action:
            raise subprocess.TimeoutExpired(cmd, timeout)
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(installer.subprocess, "run", mock)
    return home, source, root, plist, calls, state


def legacy(home, root, plist):
    (root / "watch.py").write_text("pass\n")
    plist.write_bytes(plistlib.dumps(installer.config(home, root / "watch.py")))
    return plist.read_bytes()


def test_install_and_migrate(setup):
    home, source, root, plist, calls, state = setup
    old = legacy(home, root, plist)
    state["loaded"] = True
    watcher = installer.install(home, source)
    assert watcher.parent.parent == root and watcher.name == "watch_release.py"
    assert sorted(p.name for p in watcher.parent.iterdir()) == ["activate_release.py", "confirmed_skill.py", "watch_release.py"]
    job = plistlib.loads(plist.read_bytes())
    assert job["StartInterval"] == 300 and job["RunAtLoad"]
    assert job["ProgramArguments"] == ["/opt/homebrew/bin/python3", "-IBS", str(watcher)]
    assert watcher.parent.stat().st_mode & 0o077 == 0
    assert (root / "previous.plist").read_bytes() == old
    assert calls == ["print", "bootout", "bootstrap"]
    installer.install(home, source)
    assert state["loaded"]


@pytest.mark.parametrize("existing", [True, False])
def test_bootstrap_failure_restores_previous_state(setup, existing):
    home, source, root, plist, calls, state = setup
    if existing:
        old = legacy(home, root, plist)
    state.update(loaded=existing, fail=True)
    with pytest.raises(subprocess.CalledProcessError):
        installer.install(home, source)
    assert state["loaded"] == existing
    if existing:
        assert plist.read_bytes() == old
    else:
        assert not plist.exists()


@pytest.mark.parametrize("problem", ["foreign", "busy", "symlink", "missing", "invalid", "locked"])
def test_refuses_unsafe_migration(setup, problem):
    home, source, root, plist, calls, state = setup
    legacy(home, root, plist)
    state["loaded"] = True
    if problem == "foreign":
        plist.write_bytes(plistlib.dumps({"Label": installer.LABEL}))
    elif problem == "busy":
        state["busy"] = True
    elif problem == "symlink":
        other = plist.rename(root / "other")
        plist.symlink_to(other)
    elif problem == "missing":
        (source / "watch_release.py").unlink()
    elif problem == "invalid":
        (source / "activate_release.py").write_text("bad: !")
    else:
        (root / ".install-lock").mkdir()
    old = plist.read_bytes()
    with pytest.raises((ValueError, OSError, SyntaxError)):
        installer.install(home, source)
    assert state["loaded"] and plist.read_bytes() == old
    assert "bootout" not in calls and "bootstrap" not in calls


@pytest.mark.parametrize("timeout", ["bootout", "bootstrap"])
def test_ambiguous_launchctl_exit_preserves_registered_job(setup, timeout):
    home, source, root, plist, calls, state = setup
    old = legacy(home, root, plist)
    state.update(loaded=True, timeout=timeout)
    with pytest.raises((subprocess.TimeoutExpired, RuntimeError)):
        installer.install(home, source)
    assert state["loaded"]
    assert (root / "previous.plist").read_bytes() == old
    assert (plist.read_bytes() == old) == (timeout == "bootout")


def test_first_install(setup):
    home, source, root, plist, calls, state = setup
    watcher = installer.install(home, source)
    assert state["loaded"] and calls == ["print", "bootstrap"]
    assert plistlib.loads(plist.read_bytes()) == installer.config(home, watcher)
    assert not (root / "previous.plist").exists()
