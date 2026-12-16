"""No credentials, network or actual native prompts."""
import subprocess

import pytest

from automation import confirmed_skill as c

ROOT = "skills/situational/meeting-followup/"
OLD = "---\nname: meeting-followup\ndescription: Sample\n---\n\n# Recap\n"
NEW = OLD.replace("\n---\n", '\nmetadata:\n  version: "1.0.0"\n---\n')
BASE, HEAD, TREE = (char * 40 for char in "abc")


def blobs():
    return {ROOT + "README.md": ["Old", "New"], ROOT + "SKILL.md": [OLD, NEW]}


def test_scope():
    c.validate(blobs())
    data = blobs()
    data[ROOT+"SKILL.md"] = [NEW, NEW.replace("1.0.0", "1.0.1")]
    c.validate(data)


@pytest.mark.parametrize("fault", ["operator", "core", "ci", "mixed", "missing", "body",
                                   "version", "security", "foreign", "script"])
def test_denied(fault):
    data = blobs()
    if fault in ("operator", "ci", "mixed", "script"):
        name = {"operator": "automation/selected_operator.py", "ci": ".github/workflows/ci.yml",
                "mixed": "README.md", "script": ROOT+"scripts/go.py"}[fault]
        data[name] = ["a", "b"]
    elif fault in ("core", "foreign"):
        other = "skills/heman-dev/" if fault == "core" else "skills/extras/security-audit/"
        data = {key.replace(ROOT, other): value for key, value in data.items()}
    elif fault == "missing":
        data.pop(ROOT+"SKILL.md")
    elif fault == "security":
        data[ROOT+"README.md"][1] = "Change merge permissions"
    else:
        data[ROOT+"SKILL.md"][1] = NEW + "change" if fault == "body" else NEW.replace("1.0.0", "2.0.0")
    with pytest.raises(ValueError):
        c.validate(data)


@pytest.mark.parametrize("reply", ["Cancel", "", "Publish review", "Approve and merge"])
def test_owner_confirmation(monkeypatch, reply):
    def dialog(cmd, **options):
        assert cmd[0] == "/usr/bin/osascript" and options["timeout"] == 100
        assert all(x in cmd[-1] for x in ("heman-skills", "#17", "main", BASE, HEAD, TREE))
        assert 'default button "Cancel"' in cmd[2]
        return subprocess.CompletedProcess(cmd, 0, stdout=reply+"\n")
    monkeypatch.setattr(subprocess, "run", dialog)
    if reply == "Approve and merge":
        c.confirm(17, BASE, HEAD, TREE)
    else:
        with pytest.raises(ValueError):
            c.confirm(17, BASE, HEAD, TREE)


@pytest.mark.parametrize("lane", [None, "update", "feature", "cleanup", "hotfix"])
def test_confirmed_session(lane):
    from pathlib import Path
    patch = (Path(c.__file__).parent / "confirmed-guides/operator.patch").read_text()
    if lane == "hotfix":
        c.require_hotfix({"lane": lane})
    else:
        with pytest.raises(ValueError):
            c.require_hotfix({"lane": lane})
    assert "     authority(repo,mode, a, enrolled)\n+    if mode=='confirmed':\n+        from confirmed_skill import require_hotfix\n+        require_hotfix(s)" in patch
