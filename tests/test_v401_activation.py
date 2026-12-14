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
    (core / "SKILL.md").write_text('---\nname: heman-dev\ndescription: Test\nmetadata:\n  version: "4.0.1"\n---\n')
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
        assert "4.0.1" in (active / "skills/heman-dev/SKILL.md").read_text()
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
