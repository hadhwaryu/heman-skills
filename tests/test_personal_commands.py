from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_personal_commands():
    section = (ROOT / "README.md").read_text().split("### Personal", 1)[1].split("### ", 1)[0]
    for name in ("heman-dev", "heman-design", "heman-readme"):
        assert f"[{name}]" in section
    entry = (ROOT / "skills/extras/heman-readme/SKILL.md").read_text()
    assert "name: heman-readme\n" in entry and "Heman README" in entry
    assert 'version: "3.5.0"' in entry and "readme-engineering" not in entry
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


def test_readme_header_guidance():
    skill = ROOT / "skills/extras/heman-readme"
    entry = (skill / "SKILL.md").read_text()
    playbook = (skill / "references/playbook.md").read_text()
    assert "single accent" not in playbook
    assert "project palette" in entry and "action links" in entry
    header = playbook.split("## Badge row and expandable visuals", 1)[1].split("Place a diagram", 1)[0]
    for rule in ("Fact row", "Action row", "Link each badge to its evidence",
                 "Omit empty rows", "one action", "320px", "desktop",
                 "light and dark", "images disabled", "wrapping between badges"):
        assert rule in header, rule


def test_redesign_has_evidence_and_a_stop_condition():
    skill = ROOT / "skills/extras/heman-readme"
    entry = (skill / "SKILL.md").read_text()
    guide = "references/redesign.md"
    assert guide in entry
    review = (skill / guide).read_text().lower()
    for evidence in ("wordmark", "diagram", "keep", "redraw", "remove",
                     "two directions", "before and after", "images disabled",
                     "independent", "unverified", "95/100", "narrow"):
        assert evidence in review, evidence
    assert "evals/README.md" in entry
    cases = (skill / "evals/README.md").read_text()
    for case in ("Badge-only", "Broken demo", "Narrow edit", "Second pass"):
        assert case in cases


def test_high_scores_require_evidence_on_the_target_page():
    skill = ROOT / "skills/extras/heman-readme"
    entry = (skill / "SKILL.md").read_text()
    review = (skill / "references/redesign.md").read_text()
    rubric = (skill / "references/playbook.md").read_text()
    cases = (skill / "evals/README.md").read_text()
    assert "GitHub" in entry and "provisional" in entry
    for check in ("24px", "arrow labels", "observed output", "candidate revision",
                  "GitHub repository homepage", "linked guide", "first copyable"):
        assert check in review
    assert "14/15" in rubric and "14/15" in review
    for case in ("Wrong revision", "Tiny mark", "Detached workflow", "Invented output",
                 "Visual floor"):
        assert f"| {case} |" in cases
