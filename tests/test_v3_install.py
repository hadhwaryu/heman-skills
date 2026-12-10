import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "skills/heman-dev/scripts/install.py"


def run(home, action):
    return subprocess.run(
        [sys.executable, str(CLI), action, "--home", str(home)],
        capture_output=True, text=True, check=False,
    )


def test_install_and_doctor_are_repeatable(tmp_path):
    assert run(tmp_path, "doctor").returncode == 1
    for _ in range(2):
        result = run(tmp_path, "install")
        assert result.returncode == 0, result.stderr
        assert run(tmp_path, "doctor").returncode == 0
    for adapter in (".agents", ".cursor", ".claude"):
        skill = tmp_path / adapter / "skills/heman-dev"
        assert skill.resolve() == ROOT / "skills/heman-dev"
        assert (skill / "SKILL.md").is_file()


def test_install_preserves_user_files(tmp_path):
    skill = tmp_path / ".claude/skills/heman-dev"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text("mine")
    result = run(tmp_path, "install")
    assert result.returncode == 1
    assert "conflict" in result.stdout
    assert (skill / "SKILL.md").read_text() == "mine"


def test_broken_link_is_not_replaced(tmp_path):
    skill = tmp_path / ".cursor/skills/heman-dev"
    skill.parent.mkdir(parents=True)
    skill.symlink_to(tmp_path / "missing")
    assert run(tmp_path, "install").returncode == 1
    assert skill.readlink() == tmp_path / "missing"
