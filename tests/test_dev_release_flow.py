"""Version preparation and publication checks in isolated repositories."""
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

from automation import watch_release
from test_v3_workspace import CLI, call, git, repo

SCRIPT = CLI.with_name("release_version.py")
ROOT = CLI.parents[3]
CORE = "skills/heman-dev/SKILL.md"
PINS = "tests/test_v3_workflow.py"
FILES = (CORE, PINS, "tests/test_skill_readmes.py", "skills/heman-dev/README.md",
         "skills/heman-dev/references/workflow.md",
         "skills/heman-dev/references/agent-orchestration.md")


def commit(repo):
    git(repo, "add", ".")
    git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.org",
        "commit", "-m", "fixture")
    return git(repo, "rev-parse", "HEAD")


@pytest.fixture
def release(repo):
    for name in FILES:
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, repo / name)
    git(repo, "branch", "-m", "main")
    git(repo, "remote", "add", "origin", "https://github.com/hadhwaryu/heman-skills.git")
    base = commit(repo)
    git(repo, "update-ref", "refs/remotes/origin/main", base)
    return base


def prepare(work, base, *options, ok=True):
    result = subprocess.run([sys.executable, "-B", str(SCRIPT), base, *options],
                            cwd=work, timeout=10, text=True, capture_output=True)
    assert result.returncode == (0 if ok else 1), result.stderr
    return result.stdout + result.stderr


def test_release_required_and_idempotent(repo, release):
    state = call(repo, "start", "hotfix", "release", "--base", "main",
                 "--scope", "release", "--operation", "publish")
    work, sid = Path(state["workspace"]), state["id"]
    old = watch_release.read_version((work / CORE).read_text())
    a, b, c = map(int, old.split("."))
    new = f"{a}.{b}.{c+1}"
    (work / "skills/heman-dev/new.py").write_text("# new")
    bad = commit(work)
    call(repo, "transition", sid, "verify")
    args = ["coordinate", sid, "1", "verified", "suite", release]
    assert "version" in call(repo, *args, bad, "fixture", success=False)
    call(repo, "check-delivery", sid, "publish", success=False)
    call(repo, "transition", sid, "build")
    assert "version" in prepare(work, release, ok=False)
    prepare(work, release, "--apply")
    for name in FILES:
        assert (work / name).read_text() == (repo / name).read_text().replace(old, new)
    assert watch_release.read_version((work / CORE).read_text()) == new
    head = commit(work)
    prepare(work, release, "--apply")
    prepare(work, release)
    assert not git(work, "status", "--porcelain")
    call(repo, "transition", sid, "verify")
    call(repo, *args, head, "fixture")
    assert call(repo, "check-delivery", sid, "publish")["operations"] == ["publish"]


def test_unrelated_work_and_deleted_reference(repo, release):
    (repo / "README.md").write_text("elsewhere")
    prepare(repo, release, "--apply")
    assert not git(repo, "diff", release)
    (repo / FILES[-1]).unlink()
    prepare(repo, release, ok=False)


@pytest.mark.parametrize("fault", ["symlink", "malformed", "downgrade", "pin", "invalid-base"])
def test_refuse_inconsistent_inputs_before_writing(repo, release, fault):
    core, pin = repo / CORE, repo / PINS
    version = watch_release.read_version(core.read_text())
    core.write_text(core.read_text() + "\nNew behavior.\n")
    if fault == "symlink":
        target = repo.parent / "outside"
        pin.rename(target)
        pin.symlink_to(target)
    elif fault == "pin":
        pin.write_text(pin.read_text().replace("# Heman Dev ", "# Not a pin "))
    elif fault in ("malformed", "downgrade"):
        core.write_text(core.read_text().replace(version, "0.0.1" if fault == "downgrade" else "bad"))
    else:
        release = "bad-ref"
    before = [(repo / name).read_bytes() for name in FILES]
    prepare(repo, release, "--apply", ok=False)
    assert before == [(repo / name).read_bytes() for name in FILES]


def test_release_guidance_and_version():
    core = (ROOT / CORE).read_text()
    assert "release_version.py" in core
    assert "heman-last-activation.json" in core
    assert "manual merge" in core.lower()


def test_generated_release_activates_once(repo, release, tmp_path, monkeypatch):
    import base64
    import json

    home = tmp_path / "home"
    sources = home / ".agents/skill-sources"
    old = sources / ("heman-skills-" + release)
    shutil.copytree(repo / "skills", old / "skills")
    active = sources / "heman-skills-active"
    active.symlink_to(old)
    for adapter in (".agents", ".claude", ".cursor"):
        links = home / adapter / "skills"
        links.mkdir(parents=True)
        (links / "heman-dev").symlink_to(active / "skills/heman-dev")
    change = repo / "skills/heman-dev/references/change.md"
    change.write_text("Changed behavior")
    prepare(repo, release, "--apply")
    head = commit(repo)
    tree = git(repo, "rev-parse", "HEAD^{tree}")
    content = base64.b64encode((repo / CORE).read_bytes()).decode()
    monkeypatch.setattr(watch_release, "main_tip", lambda: (head, tree))
    monkeypatch.setattr(watch_release, "api", lambda _: dict(encoding="base64", content=content))

    def fetch():
        git(Path.cwd(), "init", "--bare")
        git(Path.cwd(), "fetch", str(repo), "refs/heads/main:refs/remotes/origin/main")

    def approve(candidate, base):
        assert (candidate, base) == (head, release)
        return 123

    monkeypatch.setattr(watch_release, "fetch", fetch)
    monkeypatch.setattr(watch_release, "review", approve)
    receipt = watch_release.run(home)
    assert receipt["active"] == head and receipt["tree"] == tree and receipt["prs"] == [123]
    assert json.loads((home / ".agents/heman-last-activation.json").read_text()) == receipt
    for adapter in (".agents", ".claude", ".cursor"):
        link = home / adapter / "skills/heman-dev"
        assert (link / "references/change.md").read_text() == "Changed behavior"
        assert (link / "SKILL.md").read_bytes() == (repo / CORE).read_bytes()
    assert watch_release.run(home)["active"] == head
    assert old.is_dir()


def test_explicit_higher_version_and_history(repo, release):
    core = repo / CORE
    old = watch_release.read_version(core.read_text())
    major = int(old.split(".")[0])
    new = f"{major + 1}.0.0"
    core.write_text(core.read_text().replace(old, new) + f"\nPreviously {old}\n")
    prepare(repo, release, "--apply")
    assert watch_release.read_version(core.read_text()) == new
    assert f"Previously {old}" in core.read_text()
    prepare(repo, release)


def test_prepare_rejects_stale_main(repo, release):
    (repo / "elsewhere").write_text("new main")
    newer = commit(repo)
    git(repo, "update-ref", "refs/remotes/origin/main", newer)
    (repo / CORE).write_text((repo / CORE).read_text() + "\nNew guidance\n")
    assert "main" in prepare(repo, release, "--apply", ok=False)
