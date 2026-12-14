from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_personal_commands():
    section = (ROOT / "README.md").read_text().split("### Mine", 1)[1].split("### ", 1)[0]
    for name in ("heman-dev", "heman-design", "heman-readme"):
        assert f"[{name}]" in section
    entry = (ROOT / "skills/extras/heman-readme/SKILL.md").read_text()
    assert "name: heman-readme\n" in entry and "Heman README" in entry
    assert "`readme-engineering`" in entry and "2.x" in entry
    assert "read-only" in entry and "unavailable" in entry
