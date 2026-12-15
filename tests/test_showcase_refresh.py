import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/extras/heman-readme/scripts/impact.py"


def run(payload):
    return subprocess.run([sys.executable, str(SCRIPT)], input=payload, text=True,
                          capture_output=True, timeout=5)


def test_only_affected_surfaces():
    old = {"shortcut": ["F1", ["readme", "video", "screenshot"]],
           "release": ["source", ["site", "readme"]],
           "model": ["small", ["diagram"]]}
    new = dict(old, shortcut=["F2", ["site"]], release=["installer", ["site"]])
    result = run(json.dumps([old, new]))
    assert result.returncode == 0
    assert json.loads(result.stdout) == {"shortcut": ["readme", "screenshot", "site", "video"],
                                        "release": ["readme", "site"]}
    assert json.loads(run(json.dumps([old, old])).stdout) == {}


def test_removed_and_added():
    assert json.loads(run('[{"old":["a",["site"]]},{"new":["b",["diagram"]]}]').stdout) == {
        "old": ["site"], "new": ["diagram"]}


@pytest.mark.parametrize("bad", ["x" * 70000, "{}", "[{},null]", '[{},{"a":[1,[]]}]',
                                 '[{},{"../private":["secret",["site"]]}]',
                                 '[{},{"a":["secret",["<script>"]]}]',
                                 '[{},{"a":["x",["site"]],"a":["y",["site"]]}]'])
def test_invalid_input_is_redacted(bad):
    r = run(bad)
    assert r.returncode == 2 and not r.stdout and r.stderr == "Invalid impact input\n"


def test_values_are_opaque(tmp_path):
    path = tmp_path / "private"
    r = run(json.dumps([{}, {"demo": [f"<script>touch {path}</script>", ["site"]]}]))
    assert json.loads(r.stdout) == {"demo": ["site"]}
    assert not path.exists()


def test_discover_both(tmp_path):
    subprocess.run([sys.executable, str(ROOT / "skills/heman-dev/scripts/install.py"),
                    "install", "--home", str(tmp_path)], check=True, timeout=15)
    for adapter in (".agents", ".cursor", ".claude"):
        assert not (tmp_path / adapter / "skills/readme-engineering").is_symlink()
        for name in ("heman-readme", "project-showcase"):
            link = tmp_path / adapter / "skills" / name
            assert link.resolve() == ROOT / "skills/extras" / name
            assert (link / "SKILL.md").is_file()
