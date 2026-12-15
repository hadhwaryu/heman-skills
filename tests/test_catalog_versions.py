"""Independent releases for all installed skill sections."""
from pathlib import Path
import shutil

import pytest

from test_dev_release_flow import CORE, ROOT, commit, prepare, release
from test_v3_workspace import call, git, repo


def add_skill(repo, section, name, version=None):
    path = repo / "skills" / section / name / "SKILL.md"
    path.parent.mkdir(parents=True)
    meta = f'metadata:\n  version: "{version}"\n' if version else ""
    path.write_text(f"---\nname: {name}\ndescription: Test\n{meta}---\nOriginal\n")
    return path


def baseline(repo):
    base = commit(repo)
    git(repo, "update-ref", "refs/remotes/origin/main", base)
    return base


def test_all_sections_independent_and_repeatable(repo, release):
    a = add_skill(repo, "extras", "a", "2.0.9")
    b = add_skill(repo, "situational", "b")
    c = add_skill(repo, "human", "c", "1.0.0")
    keep = add_skill(repo, "extras", "keep")
    base = baseline(repo)
    untouched = [f.read_bytes() for f in (keep, repo / CORE)]
    (a.parent / "helper.py").write_text("pass")
    b.write_text(b.read_text() + "Changed")
    c.write_text(c.read_text().replace("1.0.0", "2.0.0"))
    prepare(repo, base, ok=False)
    prepare(repo, base, "--apply")
    assert 'version: "2.0.10"' in a.read_text()
    assert 'metadata:\n  version: "1.0.0"\n---' in b.read_text()
    assert 'version: "2.0.0"' in c.read_text()
    assert untouched == [f.read_bytes() for f in (keep, repo / CORE)]
    commit(repo)
    prepare(repo, base, "--apply")
    assert not git(repo, "status", "--porcelain")
    prepare(repo, base)


def test_publication_blocks_missing_specialist_release(repo, release):
    a = add_skill(repo, "extras", "tool", "1.0.0")
    base = baseline(repo)
    state = call(repo, "start", "hotfix", "test", "--base", "main",
                 "--scope", "update tool", "--operation", "publish")
    work, sid = Path(state["workspace"]), state["id"]
    (work / a.relative_to(repo)).write_text(a.read_text() + "Change")
    head = commit(work)
    call(repo, "transition", sid, "verify")
    args = ["coordinate", sid, "1", "verified", "suite", base]
    assert "version" in call(repo, *args, head, "test", success=False)
    prepare(work, base, "--apply")
    call(repo, *args, commit(work), "test")
    call(repo, "check-delivery", sid, "publish")


@pytest.mark.parametrize("fault", ["downgrade", "malformed", "duplicate", "missing", "link", "new"])
def test_invalid_mix_leaves_everything_unchanged(repo, release, fault):
    a = add_skill(repo, "extras", "first", "1.2.3")
    b = add_skill(repo, "human", "last", "2.0.0")
    base = baseline(repo)
    a.write_text(a.read_text() + "Change")
    before = a.read_bytes()
    if fault == "link":
        b.unlink()
        b.symlink_to(a)
    elif fault == "missing":
        b.unlink()
    elif fault == "new":
        add_skill(repo, "extras", "new")
    else:
        value = {"downgrade": "1.0.0", "duplicate": '2.0.0"\n  version: "2.0.0',
                 "malformed": "01.2.3"}[fault]
        b.write_text(b.read_text().replace("2.0.0", value))
    prepare(repo, base, "--apply", ok=False)
    assert a.read_bytes() == before


def test_real_catalog_and_test_pins(repo, release):
    for section in ("extras", "human", "situational"):
        for src in (ROOT / "skills" / section).glob("*/SKILL.md"):
            dest = repo / src.relative_to(ROOT)
            dest.parent.mkdir(parents=True)
            shutil.copyfile(src, dest)
    for name in ("test_personal_commands.py", "test_heman_design.py"):
        shutil.copyfile(ROOT / "tests" / name, repo / "tests" / name)
    base = baseline(repo)
    for path in (repo / "skills").glob("*/*/SKILL.md"):
        (path.parent / "example.md").write_text("example")
    prepare(repo, base, "--apply")
    prepare(repo, base)
    for path in (repo / "skills").glob("*/*/SKILL.md"):
        assert '  version: "' in path.read_text().split("---")[1]
    for skill, pin in (("heman-readme", "test_personal_commands"), ("heman-design", "test_heman_design")):
        text = (repo / "skills/extras" / skill / "SKILL.md").read_text()
        value = text.split('  version: "')[1].split('"')[0]
        assert value in (repo / "tests" / f"{pin}.py").read_text()


def test_duplicate_identity_rejected(repo, release):
    skill = add_skill(repo, "extras", "sample", "1.0.0")
    base = baseline(repo)
    skill.write_text(skill.read_text().replace("description:", "name: other\ndescription:"))
    prepare(repo, base, "--apply", ok=False)
