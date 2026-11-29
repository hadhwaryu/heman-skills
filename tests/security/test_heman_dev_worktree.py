"""Branch and subagent rules for heman-dev (no linked worktrees).

Category: input validation + prompt injection (docs/security.md).
The skill is the control agents follow.
"""
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2] / "skills" / "heman-dev" / "SKILL.md"


def test_named_branch_slug_is_kebab_not_user_path():
    text = SKILL.read_text(encoding="utf-8")
    assert "letters, numbers, hyphens" in text
    assert "Do not put user text in the branch name beyond the slug" in text
    assert "git worktree add" not in text
    assert ".env" in text
