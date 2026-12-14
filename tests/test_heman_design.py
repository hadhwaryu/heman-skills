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


def test_readme_design_has_its_own_route():
    row = next(line for line in TEXT.splitlines() if line.startswith("| Repository README"))
    assert "readme-engineering" in row and "Impeccable Read" in row
    assert "explicit" in TEXT.split("## Repository README")[1].split("## ")[0]
    assert "full README" in TEXT


def test_public_name_and_legacy_commands():
    meta, body = TEXT.split("---")[1:3]
    assert "version: \"2.0.0\"" in meta
    assert "name: heman-design" in meta
    for alias in ("Heman Design", "/heman-design", "@heman-design"):
        assert alias in meta
    assert "# Heman Design" in body
    assert "He-Man Design" not in TEXT.split("---", 2)[2]
    assert "He-Man Design" not in SKILL.with_name("README.md").read_text()


def test_design_contracts_are_scoped_to_their_phase():
    sections = {
        "Discover the product": ["primary user", "first decision", "failure", "success"],
        "Choose a direction": ["two", "preserve", "research", "references/direction.md"],
        "Use the installed specialists": ["host catalog", "archived", "unavailable", "accessibility-engineering"],
        "Inspect, fix and verify": ["before and after", "keyboard", "recovery", "independent", "references/review.md"],
    }
    for heading, required in sections.items():
        section = TEXT.split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]
        for requirement in required:
            assert requirement in section.lower(), (heading, requirement)
    assert "Do not publish or ship." in TEXT.partition("## Discover")[0]
    assert "untrusted" in TEXT
    assert "no edits" in TEXT


def test_review_uses_evidence_and_gates():
    guide = (SKILL.parent / "references/review.md").read_text()
    weights = [int(row.split("|")[2]) for row in guide.splitlines()
               if row.startswith("| ") and row.split("|")[2].strip().isdigit()]
    assert len(weights) == 9 and sum(weights) == 100
    for term in ("unverified", "independent", "block", "retest", "duplicate"):
        assert term in guide.lower()
    direction = (SKILL.parent / "references/direction.md").read_text()
    assert "DESIGN.md" in direction and "permission" in direction


def test_observable_acceptance_checks():
    discovery = TEXT.split("## Discover the product")[1].split("## Choose a direction")[0]
    assert "measure" in discovery and "keystrokes" in discovery
    verification = TEXT.split("## Inspect, fix and verify")[1].split("## Trade Researcher")[0]
    for condition in ("exactly once", "combined conditions", "unaffected state"):
        assert condition in verification
