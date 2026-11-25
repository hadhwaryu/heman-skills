"""Worktree path rules: id is local entropy, never user text.

Category: input validation (docs/security.md). The skill is the control agents follow.
"""
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2] / "skills" / "heman-dev" / "SKILL.md"


def test_worktree_path_rejects_user_text():
    text = SKILL.read_text(encoding="utf-8")
    assert "Do not put user text in the worktree path" in text
    assert "must match `^[0-9]{6}$`" in text
    assert ".env" in text
    assert "do not force-remove" in text
    assert "git worktree move" not in text
