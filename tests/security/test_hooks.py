"""Smoke tests for Cursor hook decide() helpers (.cursor/hooks).

bandit (when added in CI) should target .cursor/hooks and skills/**/scripts only.
"""
import guard_read
import guard_shell


def test_guard_read_denies_env():
    result = guard_read.decide(".env")
    assert result.get("permission") == "deny"


def test_guard_read_allows_env_example():
    result = guard_read.decide(".env.example")
    assert result.get("permission") == "allow"


def test_guard_shell_denies_cat_env():
    result = guard_shell.decide("cat .env")
    assert result.get("permission") == "deny"


def test_guard_shell_allows_harmless():
    result = guard_shell.decide("python -m pytest -q")
    assert result.get("permission") == "allow"
