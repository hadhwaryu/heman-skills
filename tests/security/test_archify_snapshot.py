import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HELPER = ROOT / "skills/human/archify/scripts/snapshot.py"


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()


def make_repo(tmp_path):
    git(tmp_path, "init", "-b", "main")
    git(tmp_path, "config", "user.email", "test@example.com")
    git(tmp_path, "config", "user.name", "Test")
    (tmp_path / "app.py").write_text("committed = True\n")
    git(tmp_path, "add", "app.py")
    git(tmp_path, "commit", "-m", "Fixture")
    return tmp_path


def test_snapshot_uses_named_repo_and_leaves_local_state_out(tmp_path):
    repo = make_repo(tmp_path)
    (repo / "app.py").write_text("dirty = True\n")
    (repo / ".env").write_text("TOKEN=fake-test-secret\n")
    before = git(repo, "status", "--porcelain")
    output = subprocess.check_output([sys.executable, str(HELPER), str(repo)], text=True)
    bundle = json.loads(output)
    source = Path(bundle["source"])
    assert not source.is_relative_to(repo)
    assert not Path(bundle["output"]).is_relative_to(repo)
    assert (source / "app.py").read_text() == "committed = True\n"
    assert not (source / ".env").exists()
    assert git(source, "rev-parse", "HEAD") == git(repo, "rev-parse", "HEAD")
    assert git(repo, "status", "--porcelain") == before


def test_snapshot_rejects_tracked_secret_and_symlink(tmp_path):
    repo = make_repo(tmp_path)
    (repo / ".env").write_text("TOKEN=fake-test-secret\n")
    git(repo, "add", "-f", ".env")
    git(repo, "commit", "-m", "Unsafe fixture")
    result = subprocess.run([sys.executable, str(HELPER), str(repo)], capture_output=True, text=True)
    assert result.returncode != 0
    assert "unsafe tracked entries" in result.stderr
    assert "fake-test-secret" not in result.stderr
    git(repo, "rm", "-f", ".env")
    (repo / "unsafe-link").symlink_to("/etc/passwd")
    git(repo, "add", "unsafe-link")
    git(repo, "commit", "-m", "Symlink fixture")
    result = subprocess.run([sys.executable, str(HELPER), str(repo)], capture_output=True, text=True)
    assert result.returncode != 0
    assert "unsafe tracked entries" in result.stderr
