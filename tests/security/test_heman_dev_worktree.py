"""Session branch inputs and isolation rules."""
from pathlib import Path

CORE = Path(__file__).resolve().parents[2] / "skills" / "heman-dev"


def test_named_branch_slug_is_kebab_not_user_path():
    text = (CORE / "SKILL.md").read_text(encoding="utf-8")
    assert "Never switch or\ndelete another session's branch" in text
    assert ".env" in text
    runtime = (CORE / "scripts/session.py").read_text()
    assert 're.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug)' in runtime
