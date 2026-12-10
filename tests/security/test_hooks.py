"""Smoke tests for Cursor hook decide() helpers (.cursor/hooks).

bandit (when added in CI) should target .cursor/hooks and skills/**/scripts only.
"""
import io
import json
import runpy
import sys
from pathlib import Path

import guard_read
import guard_shell

HOOKS = Path(__file__).resolve().parents[2] / ".cursor" / "hooks"


def test_guard_read_denies_env():
    result = guard_read.decide(".env")
    assert result.get("permission") == "deny"


def test_guard_read_allows_env_example():
    result = guard_read.decide(".env.example")
    assert result.get("permission") == "allow"


def test_guard_read_allows_ordinary_file():
    result = guard_read.decide("README.md")
    assert result.get("permission") == "allow"


def test_guard_read_denies_private_key_name():
    result = guard_read.decide("id_rsa")
    assert result.get("permission") == "deny"
    assert "Blocked" in result.get("user_message", "")


def test_guard_shell_denies_cat_env():
    result = guard_shell.decide("cat .env")
    assert result.get("permission") == "deny"


def test_guard_shell_allows_harmless():
    result = guard_shell.decide("python -m pytest -q")
    assert result.get("permission") == "allow"


def test_guard_shell_asks_on_force_push():
    result = guard_shell.decide("git push --force origin topic")
    assert result.get("permission") == "ask"


def _run_hook_main(script: Path, stdin_text: str, monkeypatch) -> dict:
    monkeypatch.setattr(sys, "stdin", io.StringIO(stdin_text))
    buf = io.StringIO()
    monkeypatch.setattr(sys, "stdout", buf)
    runpy.run_path(str(script), run_name="__main__")
    return json.loads(buf.getvalue())


def test_guard_read_cli_denies_secret_path(monkeypatch):
    out = _run_hook_main(
        HOOKS / "guard_read.py",
        json.dumps({"file_path": "/tmp/.env"}),
        monkeypatch,
    )
    assert out.get("permission") == "deny"


def test_guard_read_cli_handles_bad_json(monkeypatch):
    out = _run_hook_main(HOOKS / "guard_read.py", "not-json", monkeypatch)
    assert out.get("permission") == "allow"


def test_guard_shell_cli_allows_harmless(monkeypatch):
    out = _run_hook_main(
        HOOKS / "guard_shell.py",
        json.dumps({"command": "python -m pytest -q"}),
        monkeypatch,
    )
    assert out.get("permission") == "allow"


def test_guard_shell_cli_handles_bad_json(monkeypatch):
    out = _run_hook_main(HOOKS / "guard_shell.py", "{", monkeypatch)
    assert out.get("permission") == "allow"
