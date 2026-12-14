"""Contract checks for the discoverable design instructions."""
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills/extras/heman-design/SKILL.md"
TEXT = SKILL.read_text()


def test_invocation_and_limits():
    assert "He-Man Design" in TEXT.split("---")[1]
    assert "review only" in TEXT
    assert "unavailable" in TEXT
    assert "Do not weaken escaping tests" in TEXT


def test_surface_choices():
    for surface, expected in [
        ("Dashboard", "Operate"), ("Native", "Operate"),
        ("Landing", "Persuade"), ("Portfolio", "Experience"),
        ("Documentation", "Read"), ("Trade Researcher", "Operate"),
    ]:
        row = next(line for line in TEXT.splitlines() if line.startswith("| " + surface))
        assert "Impeccable" in row and expected in row
        assert ("Hallmark" in row) == (surface in {"Landing", "Portfolio"})
