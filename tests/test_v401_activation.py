"""Use a disposable home with the same three stable link roots as production."""
from pathlib import Path
import subprocess
import sys

import pytest

from test_v3_workspace import git, repo

CLI = Path(__file__).resolve().parents[1] / "automation/activate_release.py"


@pytest.fixture
def installation(repo, tmp_path):
    home = tmp_path / "home"
    sources = home / ".agents/skill-sources"
    old = sources / "old"
    old.mkdir(parents=True)
    active = sources / "heman-skills-active"
    active.symlink_to(old)
    core = repo / "skills/heman-dev"
    core.mkdir(parents=True)
    (core / "helper.py").write_text("x = 1\n")
    (core / "SKILL.md").write_text('---\nname: heman-dev\ndescription: Test\nmetadata:\n  version: "4.0.3"\n---\n')
    for adapter in [".agents", ".claude", ".cursor"]:
        links = home / adapter / "skills"
        links.mkdir(parents=True)
        (links / "heman-dev").symlink_to(active / "skills/heman-dev")
    git(repo, "add", "skills")
    git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-m", "release")
    commit = git(repo, "rev-parse", "HEAD")
    git(repo, "update-ref", "refs/remotes/origin/main", commit)
    args = [sys.executable, str(CLI), commit, git(repo, "rev-parse", "HEAD^{tree}"),
            "--home", str(home), "--previous", str(old)]
    return active, args


def run(repo, args):
    return subprocess.run(args, cwd=repo, capture_output=True, timeout=12, text=True)


def test_exact_release_preserves_previous_and_is_repeatable(repo, installation):
    active, args = installation
    for _ in range(2):
        result = run(repo, args)
        assert result.returncode == 0, result.stderr
        assert "4.0.3" in (active / "skills/heman-dev/SKILL.md").read_text()
        assert Path(args[-1]).is_dir()


@pytest.mark.parametrize("problem", ["advanced", "tree", "unmanaged", "pin"])
def test_activation_preserves_unverified_installation(repo, installation, problem):
    active, args = installation
    if problem == "advanced":
        git(repo, "update-ref", "refs/remotes/origin/main", git(repo, "rev-parse", "HEAD^"))
    elif problem == "tree":
        args[3] = "f"*40
    elif problem == "pin":
        args[-1] += "-unexpected"
    else:
        (active.parents[2] / ".cursor/skills/heman-dev").unlink()
    assert run(repo, args).returncode == 1
    assert active.resolve().name == "old"


@pytest.mark.parametrize("poison", [False, True])
def test_retry_rebuilds_from_git_after_real_import(repo, installation, poison):
    active, args = installation
    assert run(repo, args).returncode == 0
    for _ in range(2):
        previous = active.resolve()
        core = previous / "skills/heman-dev"
        subprocess.run([sys.executable, "-E", "-c", "import helper"], cwd=core, timeout=10, check=True)
        cache, = (core / "__pycache__").glob("*.pyc")
        if poison:
            cache.write_bytes(b"untrusted")
        result = run(repo, args)
        assert result.returncode == 0, result.stderr
        assert active.resolve() != previous and cache.exists()
        assert not list(active.resolve().rglob("*.pyc"))
        assert (active / "skills/heman-dev/helper.py").read_text() == "x = 1\n"
        assert run(repo, args).returncode == 0


@pytest.mark.parametrize("problem", ["link", "source", "extra", "unknown-module"])
def test_cache_never_masks_unreviewed_changes(repo, installation, problem):
    active, args = installation
    assert run(repo, args).returncode == 0
    previous = active.resolve()
    core = previous / "skills/heman-dev"
    cache = core / "__pycache__"
    cache.mkdir()
    entry = cache / "helper.cpython-311.pyc"
    if problem == "link":
        entry.symlink_to(core / "helper.py")
    else:
        entry.write_bytes(b"cache")
        if problem == "source":
            (core / "helper.py").write_text("x = 2\n")
        elif problem == "extra":
            (cache / "unexpected").touch()
        else:
            (cache / "unknown.cpython-311.pyc").touch()
    assert run(repo, args).returncode == 1
    assert active.resolve() == previous


def test_upgrade_from_rebuilt_snapshot_keeps_previous(repo, installation):
    active, args = installation
    assert run(repo, args).returncode == 0
    core = active / "skills/heman-dev"
    subprocess.run([sys.executable, "-E", "-c", "import helper"], cwd=core, timeout=10, check=True)
    assert run(repo, args).returncode == 0
    previous = active.resolve()
    (repo / "skills/heman-dev/helper.py").write_text("x = 2\n")
    git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-am", "patch")
    args[2] = git(repo, "rev-parse", "HEAD")
    args[3] = git(repo, "rev-parse", "HEAD^{tree}")
    args[-1] = str(previous)
    git(repo, "update-ref", "refs/remotes/origin/main", args[2])
    assert run(repo, args).returncode == 0
    assert (core / "helper.py").read_text() == "x = 2\n"
    assert (previous / "skills/heman-dev/helper.py").read_text() == "x = 1\n"
