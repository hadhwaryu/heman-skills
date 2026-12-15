"""Exercise the watcher with an isolated snapshot and simulated provider."""
import base64
import json
from pathlib import Path
import shutil

import pytest

from automation import watch_release as watcher
from test_v3_workspace import git, repo
from test_v401_activation import installation


def skill(name, version):
    metadata = f'metadata:\n  version: "{version}"\n' if version else ''
    return f'---\nname: {name}\ndescription: Test\n{metadata}---\n'


def commit(repo):
    git(repo, "add", ".")
    git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.org",
        "commit", "-m", "test")
    return git(repo, "rev-parse", "HEAD")


@pytest.fixture
def catalog(repo, installation, monkeypatch):
    active, _ = installation
    home = active.parents[2]
    git(repo, "branch", "-m", "main")
    for section, name, version in (("extras", "demo", "1.0.9"), ("human", "prose", None),
                                   ("situational", "other", None)):
        folder = repo / "skills" / section / name
        folder.mkdir(parents=True)
        (folder / "SKILL.md").write_text(skill(name, version))
        for adapter in (".agents", ".claude", ".cursor"):
            (home / adapter / "skills" / name).symlink_to(active / folder.relative_to(repo))
    original = commit(repo)
    old = active.parent / ("heman-skills-" + original)
    shutil.copytree(repo / "skills", old / "skills")
    active.unlink()
    active.symlink_to(old)

    def fetch():
        git(Path.cwd(), "init", "--bare")
        git(Path.cwd(), "fetch", str(repo), "refs/heads/main:refs/remotes/origin/main")

    def tip():
        return git(repo, "rev-parse", "HEAD"), git(repo, "rev-parse", "HEAD^{tree}")

    def review(head, base):
        assert head == tip()[0] and base == original
        return 88

    content = base64.b64encode((repo / watcher.CORE).read_bytes()).decode()
    monkeypatch.setattr(watcher, "main_tip", tip)
    monkeypatch.setattr(watcher, "fetch", fetch)
    monkeypatch.setattr(watcher, "review", review)
    monkeypatch.setattr(watcher, "api", lambda _: dict(encoding="base64", content=content))
    return home, active, old


def test_independent_updates_activate_without_dev_bump(repo, catalog):
    home, active, old = catalog
    (repo / "skills/extras/demo/SKILL.md").write_text(skill("demo", "1.0.10"))
    (repo / "skills/extras/demo/check.py").write_text("raise RuntimeError()")
    (repo / "skills/human/prose/SKILL.md").write_text(skill("prose", "1.0.0"))
    head = commit(repo)
    result = watcher.run(home)
    assert result["active"] == head and result["version"] == "4.0.3"
    assert result["skill_versions"] == {"demo": "1.0.10", "prose": "1.0.0"}
    assert result["prs"] == [88]
    assert json.loads((home / ".agents/heman-last-activation.json").read_text()) == result
    for adapter in (".agents", ".claude", ".cursor"):
        assert (home / adapter / "skills/demo/check.py").is_file()
    assert active.resolve() != old and old.is_dir()
    assert watcher.run(home)["active"] == head


@pytest.mark.parametrize("fault", ["same", "rollback", "missing", "malformed", "added",
                                    "removed", "wrong-name", "review"])
def test_failed_update_preserves_snapshot(repo, catalog, fault, monkeypatch):
    home, active, old = catalog
    folder = repo / "skills/extras/demo"
    (folder / "guide.md").write_text("changed")
    version = {"same": "1.0.9", "missing": None, "rollback": "1.0.8",
               "malformed": "01.0.10"}.get(fault, "1.0.10")
    entry = folder / "SKILL.md"
    entry.write_text(skill("other" if fault == "wrong-name" else "demo", version))
    if fault == "added":
        new = folder.parent / "new"
        new.mkdir()
        (new / "SKILL.md").write_text(skill("new", "1.0.0"))
    if fault == "removed":
        entry.unlink()
    if fault == "review":
        def reject(head, base):
            raise ValueError("failed CI")
        monkeypatch.setattr(watcher, "review", reject)
    commit(repo)
    with pytest.raises(ValueError):
        watcher.run(home)
    assert active.resolve() == old


def test_unrelated_change_is_idle(repo, catalog):
    home, active, old = catalog
    (repo / "README.md").write_text("docs")
    head = commit(repo)
    result = watcher.run(home)
    assert result["main"] == head and result["active"] == old.name[-40:]
    assert active.resolve() == old


def test_repeated_docs_tip_avoids_fetch(repo, catalog, monkeypatch, tmp_path):
    home, active, old = catalog
    (repo / "README.md").write_text("docs")
    commit(repo)
    status = tmp_path / "status.json"
    monkeypatch.setattr(watcher, "__file__", str(tmp_path / "watch_release.py"))
    assert watcher.poll(home, status) == 0
    monkeypatch.setattr(watcher, "fetch", lambda: pytest.fail("redundant fetch"))
    assert watcher.poll(home, status) == 0
    assert active.resolve() == old


@pytest.mark.parametrize("duplicate", ['metadata: {version: "1.0.0"}', '"metadata": {}',
                                       "metadata : {}", "  'version': 1.0.0"])
def test_ambiguous_metadata_cannot_activate(repo, catalog, duplicate):
    home, active, old = catalog
    entry = repo / "skills/extras/demo/SKILL.md"
    entry.write_text(skill("demo", "1.0.10").replace("\n---\n", f"\n{duplicate}\n---\n"))
    commit(repo)
    with pytest.raises(ValueError):
        watcher.run(home)
    assert active.resolve() == old
