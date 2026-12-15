from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_personal_commands():
    section = (ROOT / "README.md").read_text().split("### Mine", 1)[1].split("### ", 1)[0]
    for name in ("heman-dev", "heman-design", "heman-readme"):
        assert f"[{name}]" in section
    entry = (ROOT / "skills/extras/heman-readme/SKILL.md").read_text()
    assert "name: heman-readme\n" in entry and "Heman README" in entry
    assert 'version: "3.0.0"' in entry and "readme-engineering" not in entry
    assert not (ROOT / "skills/extras/readme-engineering/SKILL.md").exists()
    for path in ("references/playbook.md", "references/refresh.md", "scripts/readme_tool.py", "scripts/impact.py"):
        assert path in entry and (ROOT / "skills/extras/heman-readme" / path).is_file()
    assert "read-only" in entry and "unavailable" in entry


def test_engineering_count_follows_catalog():
    extras = ROOT / "skills/extras"
    count = sum(p.parent.name not in {"heman-design", "heman-readme"}
                for p in extras.glob("*/SKILL.md"))
    assert f"Engineering · {count}" in (ROOT / "README.md").read_text()
    for asset in ("collection", "collection-mobile"):
        assert f">{count}</text>" in (ROOT / f"docs/images/{asset}.svg").read_text()
